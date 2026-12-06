[CmdletBinding()]
param([string]$Root)

$ErrorActionPreference = 'Stop'
if (-not $Root) { $Root = Join-Path $PSScriptRoot '..' }
$Root = (Resolve-Path -LiteralPath $Root).Path
. (Join-Path $PSScriptRoot 'publish-git.ps1')

$common = (Invoke-Git @('rev-parse', '--path-format=absolute', '--git-common-dir')).Trim()
$gitDir = (Invoke-Git @('rev-parse', '--absolute-git-dir')).Trim()
$lockPath = Join-Path $common 'assess-integration.lock'
$journal = Join-Path $gitDir 'assess-publish-pending.json'
$entries = @(Invoke-Git @('worktree', 'list', '--porcelain'))
$primary = ($entries | Where-Object { $_ -like 'worktree *' } | Select-Object -First 1).Substring(9)
$branch = Get-Branch
if ($branch -eq 'refs/heads/main' -or $gitDir -eq $common) {
    throw 'Publication uniquement depuis la branche et le worktree du chantier.'
}
$pushUrl = Get-PushUrl

function Enter-Integration {
    param([Diagnostics.Process]$Push)
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($true) {
        if ($Push -and $Push.HasExited) { throw 'Git a quitte pendant son pre-push.' }
        try {
            $lock = [IO.File]::Open($lockPath, 'OpenOrCreate', 'ReadWrite', 'None')
            Write-Host "[PUBLISH] lockWaitMs=$($timer.ElapsedMilliseconds)"
            return $lock
        } catch [IO.IOException] {
            # Keep the lock file: deleting it can allow another process to lock a different inode.
            Start-Sleep -Milliseconds 100
        }
    }
}

function Assert-Candidate {
    param([string]$Candidate)
    Assert-Clean $Root
    if ((Get-Branch) -cne $branch -or (Get-Commit 'HEAD') -ne $Candidate -or
        (Get-PushUrl) -cne $pushUrl) { throw 'Le candidat ou sa destination a change.' }
}

function Save-Pending {
    param([string]$Candidate, [Diagnostics.Process]$Push)
    $data = @{ candidate = $Candidate; branch = $branch; remote = (Get-RemoteKey)
        pid = $Push.Id; started = $Push.StartTime.ToUniversalTime().Ticks.ToString() }
    [IO.File]::WriteAllText("$journal.tmp", ($data | ConvertTo-Json -Compress))
    [IO.File]::Move("$journal.tmp", $journal)
}

function Resume-Pending {
    if (-not (Test-Path -LiteralPath $journal)) { return }
    $pending = Get-Content -Raw -LiteralPath $journal | ConvertFrom-Json
    if ($pending.branch -cne $branch -or $pending.remote -cne (Get-RemoteKey) -or
        $pending.candidate -notmatch '^([0-9a-f]{40}|[0-9a-f]{64})$') {
        throw 'Publication precedente incompatible avec la branche ou la destination actuelle.'
    }
    $previous = Get-Process -Id $pending.pid -ErrorAction SilentlyContinue
    if ($previous -and $previous.StartTime.ToUniversalTime().Ticks.ToString() -eq $pending.started) {
        throw 'Le processus Git de la publication precedente est toujours actif.'
    }
    $seen = Receive-Main
    if (-not (Test-Ancestor $pending.candidate $seen)) {
        if ((Get-RemoteTip) -ne $seen) { throw 'Main a bouge pendant la verification de reprise.' }
        Remove-Item -LiteralPath $journal
        return
    }
    $lock = Enter-Integration
    $timer = [Diagnostics.Stopwatch]::StartNew()
    try {
        Sync-Primary $pending.candidate (Receive-Main -Track)
        Write-Host "[PUSH] Publication retrouvee: $($pending.candidate)"
        $pending.candidate
    } finally {
        $lock.Dispose()
        Write-Host "[PUBLISH] lockHeldMs=$($timer.ElapsedMilliseconds)"
    }
}

function Approve-Push {
    param($Pipe, $Push, [string]$Base, [string]$Candidate)
    Assert-Candidate $Candidate
    if ((Get-RemoteTip) -ne $Base) { return 'retry' }
    $lock = Enter-Integration $Push
    $timer = [Diagnostics.Stopwatch]::StartNew()
    try {
        if ((Get-RemoteTip) -ne $Base) { return 'retry' }
        Assert-Candidate $Candidate
        Assert-Primary $Base
        Save-Pending $Candidate $Push
        $writer = [IO.StreamWriter]::new($Pipe)
        $writer.WriteLine('push')
        $writer.Flush()
        Wait-Push $Push
        $remote = Receive-Main -Track
        if (-not (Test-Ancestor $Candidate $remote)) {
            if ($Push.ExitCode -ne 0 -and $remote -ne $Base -and (Get-RemoteTip) -eq $remote) {
                Remove-Item -LiteralPath $journal
                return 'retry'
            }
            throw "Push non confirme ($Candidate, code Git $($Push.ExitCode)). Relancer pour verifier."
        }
        Sync-Primary $Candidate $remote
        if ($Push.ExitCode -ne 0) { Write-Host "[PUSH] Publication retrouvee: $Candidate" }
        return $Candidate
    } finally {
        $lock.Dispose()
        Write-Host "[PUBLISH] lockHeldMs=$($timer.ElapsedMilliseconds)"
    }
}

function Publish-Candidate {
    param([string]$Base, [string]$Candidate)
    & node (Join-Path $PSScriptRoot 'quality/main-protection.mjs') $Root | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'Protections main incompatibles.' }
    $name = 'assess-publish-' + [Guid]::NewGuid().ToString('N')
    $options = [IO.Pipes.PipeOptions]::Asynchronous
    if ($PSVersionTable.Platform -eq 'Unix') {
        # An absolute socket path keeps the endpoint below the Unix path limit even with a long TMPDIR.
        $name = "/tmp/$name"
        $options = $options -bor [IO.Pipes.PipeOptions]::CurrentUserOnly
    }
    $pipe = [IO.Pipes.NamedPipeServerStream]::new($name, [IO.Pipes.PipeDirection]::Out, 1,
        [IO.Pipes.PipeTransmissionMode]::Byte, $options)
    $push = $null
    try {
        $ready = $pipe.BeginWaitForConnection($null, $null)
        Assert-Hook
        $push = Start-GitPush $name "$branch $Candidate refs/heads/main $Base"
        while (-not $ready.IsCompleted) {
            Write-PushOutput $push
            if ($push.WaitForExit(50)) {
                Write-PushOutput $push -Drain
                if ($push.ExitCode -ne 0 -and (Get-RemoteTip) -ne $Base) { return 'retry' }
                throw "Pre-push refuse ou admission absente (code Git $($push.ExitCode))."
            }
        }
        $pipe.EndWaitForConnection($ready)
        Approve-Push $pipe $push $Base $Candidate
    } finally {
        $pipe.Dispose()
        if ($push) {
            Wait-Push $push
            $push.Dispose()
        }
    }
}

$workLock = [IO.File]::Open((Join-Path $gitDir 'assess-publish.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
try {
    $candidate = Resume-Pending
    while (-not $candidate -or $candidate -eq 'retry') {
        Assert-Clean $Root
        if (Test-Path -LiteralPath (Join-Path $Root '.cache/quality/running.lock')) {
            throw 'Une validation du chantier est active ou a ete interrompue. Voir les regles de reprise.'
        }
        $base = Receive-Main
        Assert-Primary $base
        Invoke-Git @('rebase', $base) | Out-Host
        $head = Get-Commit 'HEAD'
        Assert-Candidate $head
        if ($head -eq $base) { throw 'Aucun commit de chantier a publier.' }
        $candidate = Publish-Candidate $base $head
    }
    Write-Host "[PUSH] Publie $candidate et main local synchronise. Attente CI hors verrou commun."
    & node (Join-Path $PSScriptRoot 'quality/wait-ci.mjs') $Root $candidate
    if ($LASTEXITCODE -ne 0) { throw "Push effectue, mais CI non verte ($candidate)." }
    $latest = Get-RemoteTip
    if ((Get-Branch $primary) -ne 'refs/heads/main' -or (Get-Commit 'HEAD' $primary) -ne $latest) {
        $lock = Enter-Integration
        $timer = [Diagnostics.Stopwatch]::StartNew()
        try { Sync-Primary $candidate (Receive-Main -Track) } finally {
            $lock.Dispose()
            Write-Host "[PUBLISH] lockHeldMs=$($timer.ElapsedMilliseconds)"
        }
    }
    Remove-Item -LiteralPath $journal
    Write-Host "[PASS] Livraison $candidate ; CI verte et main synchronise. Nettoyer uniquement ce chantier."
} finally {
    $workLock.Dispose()
}
