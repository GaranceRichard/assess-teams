function Invoke-Git {
    param([string[]]$Arguments, [string]$Directory = $Root)
    & git -C $Directory @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Git refuse: $($Arguments -join ' ')" }
}

function Get-Commit {
    param([string]$Ref, [string]$Directory = $Root)
    (Invoke-Git @('rev-parse', '--verify', "$Ref^{commit}") $Directory).Trim()
}

function Get-Branch {
    param([string]$Directory = $Root)
    (Invoke-Git @('symbolic-ref', 'HEAD') $Directory).Trim()
}

function Test-Ancestor {
    param([string]$Ancestor, [string]$Tip)
    & git -C $Root merge-base --is-ancestor $Ancestor $Tip
    if ($LASTEXITCODE -gt 1) { throw 'Ascendance Git impossible a verifier.' }
    $LASTEXITCODE -eq 0
}

function Assert-Clean {
    param([string]$Directory)
    if (@(Invoke-Git @('status', '--porcelain') $Directory).Count) {
        throw "Checkout sale: $Directory"
    }
}

function Assert-Primary {
    param([string]$Tip)
    Assert-Clean $primary
    if ((Get-Branch $primary) -ne 'refs/heads/main' -or
        -not (Test-Ancestor (Get-Commit 'HEAD' $primary) $Tip)) {
        throw 'Le checkout principal doit etre propre, sur main et sans divergence.'
    }
}

function Get-PushUrl {
    $urls = @(Invoke-Git @('remote', 'get-url', '--push', '--all', 'origin'))
    if ($urls.Count -ne 1) { throw 'Origin doit avoir une seule destination de push.' }
    $urls[0]
}

function Get-RemoteKey {
    $sha = [Security.Cryptography.SHA256]::Create()
    try { [Convert]::ToBase64String($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($pushUrl))) }
    finally { $sha.Dispose() }
}

function Get-RemoteTip {
    $lines = @(& git -C $Root ls-remote --exit-code --refs -- $pushUrl 'refs/heads/main')
    if ($LASTEXITCODE -ne 0 -or $lines.Count -ne 1 -or $lines[0] -notmatch '^([0-9a-f]{40}|[0-9a-f]{64})\trefs/heads/main$') {
        throw 'Main distant introuvable ou ambigu.'
    }
    $Matches[1]
}

function Receive-Main {
    param([switch]$Track)
    $fetch = @('fetch', '--no-tags')
    if (-not $Track) { $fetch += '--refmap=' }
    Invoke-Git ($fetch + @('origin', 'refs/heads/main')) | Out-Host
    # FETCH_HEAD is per worktree. Only the final integration updates origin/main.
    Get-Commit 'FETCH_HEAD'
}

function Sync-Primary {
    param([string]$Candidate, [string]$Remote)
    if (-not (Test-Ancestor $Candidate $Remote)) { throw "Push non confirme ($Candidate)." }
    Assert-Primary $Remote
    Invoke-Git @('merge', '--ff-only', $Remote) $primary | Out-Host
    if ((Get-Commit 'HEAD' $primary) -ne $Remote) { throw 'Main local reste en retard.' }
}

function Assert-Hook {
    $versioned = Join-Path $Root '.githooks/pre-push'
    $dispatcher = Join-Path $common 'assess-teams-hooks/pre-push'
    $hook = (Invoke-Git @('rev-parse', '--path-format=absolute', '--git-path', 'hooks/pre-push')).Trim()
    $hook = [IO.Path]::GetFullPath($hook)
    if ($hook -ne [IO.Path]::GetFullPath($dispatcher) -and
        $hook -ne [IO.Path]::GetFullPath($versioned)) {
        throw 'Le hook Git actif doit etre le hook de publication Assess Teams.'
    }
    if (-not (Test-Path -LiteralPath $hook -PathType Leaf) -or
        -not (Test-Path -LiteralPath $versioned -PathType Leaf) -or
        -not (Select-String -LiteralPath $versioned -SimpleMatch 'Admission protocol v1.' -Quiet)) {
        throw 'Hook pre-push versionne incompatible avec la publication optimiste.'
    }
    if ($env:OS -ne 'Windows_NT') {
        & /usr/bin/test -x $hook
        if ($LASTEXITCODE -ne 0) { throw 'Le hook pre-push doit etre executable.' }
    }
}

function Start-GitPush {
    param([string]$PipeName, [string]$Update)
    $info = [Diagnostics.ProcessStartInfo]::new()
    $info.FileName = (Get-Command git -CommandType Application | Select-Object -First 1).Source
    $info.WorkingDirectory = $Root
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $arguments = @('push', '--no-follow-tags',
        '--recurse-submodules=no', 'origin', "$($branch):refs/heads/main")
    $info.Arguments = ($arguments | ForEach-Object {
        '"' + ($_ -replace '(\\*)"', '$1$1\"' -replace '(\\+)$', '$1$1') + '"'
    }) -join ' '
    $info.EnvironmentVariables['ASSESS_PUBLISH_PIPE'] = $PipeName
    $info.EnvironmentVariables['ASSESS_PUBLISH_UPDATE'] = $Update
    $info.EnvironmentVariables['ASSESS_PUBLISH_URL'] = $pushUrl
    $process = [Diagnostics.Process]::Start($info)
    $streams = foreach ($source in @($process.StandardOutput, $process.StandardError)) {
        @{ source = $source; next = $source.ReadLineAsync() }
    }
    $process | Add-Member -NotePropertyName PublicationStreams -NotePropertyValue $streams
    $process
}

function Write-PushOutput {
    param([Diagnostics.Process]$Push, [switch]$Drain)
    foreach ($stream in $Push.PublicationStreams) {
        while ($stream.next -and ($Drain -or $stream.next.IsCompleted)) {
            $line = $stream.next.GetAwaiter().GetResult()
            if ($null -eq $line) {
                $stream.next = $null
            } else {
                Write-Host $line
                $stream.next = $stream.source.ReadLineAsync()
            }
        }
    }
}

function Wait-Push {
    param([Diagnostics.Process]$Push)
    while (-not $Push.WaitForExit(50)) { Write-PushOutput $Push }
    Write-PushOutput $Push -Drain
}
