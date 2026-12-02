[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Package,
    [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$ManifestSha256,
    [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{40}$')][string]$Source,
    [switch]$IntegrityOnly,
    [string]$Runtime,
    [string]$RuntimeAdmission,
    [string]$RuntimeAdmissionSha256
)
$ErrorActionPreference = 'Stop'
function Read-AnchoredJson([string]$Path, [string]$Hash, [string]$Label) {
    $stream = [IO.File]::OpenRead((Get-Item -LiteralPath $Path).FullName)
    try {
        if ($Hash -notmatch '^[a-f0-9]{64}$' -or (Get-FileHash -InputStream $stream).Hash -ine $Hash) {
            throw "$Label SHA-256 mismatch"
        }
        $stream.Position = 0
        $reader = [IO.StreamReader]::new($stream, [Text.Encoding]::UTF8)
        try { $reader.ReadToEnd() | ConvertFrom-Json } finally { $reader.Dispose() }
    } finally { $stream.Dispose() }
}
function Assert-FileSet([string]$Root, $Entries, [string]$Label, [string]$Exclude = '') {
    $directories = [System.Collections.Generic.Stack[string]]::new()
    $actual = [System.Collections.Generic.List[string]]::new()
    $directories.Push($Root)
    while ($directories.Count) {
        foreach ($item in Get-ChildItem -LiteralPath $directories.Pop() -Force) {
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "$Label link refused" }
            if ($item.PSIsContainer) { $directories.Push($item.FullName) }
            else {
                $relative = $item.FullName.Substring($Root.Length + 1).Replace('\', '/')
                if ($relative -cne $Exclude) { $actual.Add($relative) }
            }
        }
    }
    $declared = @($Entries | ForEach-Object { $_.path } | Sort-Object)
    if (!$declared.Count -or @($declared | Select-Object -Unique).Count -ne $declared.Count -or
        ((@($actual | Sort-Object)) -join [char]10) -cne ($declared -join [char]10)) {
        throw "Missing, duplicate or unexpected $Label file"
    }
    foreach ($entry in $Entries) {
        if ($entry.path -match '[\\:\x00-\x1f]' -or
            @($entry.path.Split('/') | Where-Object { $_ -in @('', '.', '..') -or $_ -match '[. ]$' }).Count) {
            throw "Unsafe $Label path"
        }
        $path = Join-Path $Root $entry.path
        if ((Get-Item -LiteralPath $path).Length -ne $entry.size -or
            (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $entry.sha256) {
            throw "Missing or altered $Label file"
        }
    }
    $declared
}
function Assert-Amd64([string]$File) {
    $reader = [IO.BinaryReader]::new([IO.File]::OpenRead($File))
    try {
        if ($reader.BaseStream.Length -lt 64 -or $reader.ReadUInt16() -ne 0x5a4d) {
            throw 'I01: incompatible runtime PE'
        }
        $reader.BaseStream.Position = 60
        $offset = $reader.ReadUInt32()
        if ($offset -lt 64 -or $offset -gt ($reader.BaseStream.Length - 6)) {
            throw 'I01: incompatible runtime PE'
        }
        $reader.BaseStream.Position = $offset
        if ($reader.ReadUInt32() -ne 0x4550 -or $reader.ReadUInt16() -ne 0x8664) {
            throw 'I01: incompatible runtime machine (AMD64 required)'
        }
    } finally { $reader.Dispose() }
}
function Assert-Runtime([string]$PackageRoot) {
    if (!$Runtime -or !(Test-Path -LiteralPath $Runtime -PathType Container)) {
        throw 'I01: external runtime missing'
    }
    if (!$RuntimeAdmission -or !$RuntimeAdmissionSha256 -or
        !(Test-Path -LiteralPath $RuntimeAdmission -PathType Leaf)) {
        throw 'I01: trusted runtime admission required'
    }
    if ($Runtime -notmatch '^[a-z]:\\' -or $Runtime.Substring(2).Contains(':')) {
        throw 'I01: runtime requires an absolute local path'
    }
    $folder = Get-Item -LiteralPath $Runtime
    $root = $folder.FullName.TrimEnd('\')
    if ($root.Length -le 2 -or [IO.DriveInfo]::new($root.Substring(0, 3)).DriveType -ne 'Fixed' -or
        "$root\".StartsWith("$PackageRoot\", [StringComparison]::OrdinalIgnoreCase) -or
        "$PackageRoot\".StartsWith("$root\", [StringComparison]::OrdinalIgnoreCase)) {
        throw 'I01: runtime requires a separate private directory on a local disk'
    }
    while ($folder) {
        if ($folder.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'I01: runtime link refused' }
        $folder = $folder.Parent
    }
    $admission = Read-AnchoredJson $RuntimeAdmission $RuntimeAdmissionSha256 'I01: runtime admission'
    if ($admission.format -ne 1 -or $admission.profile -cne 'REF-WIN-01' -or
        $admission.decision -cne 'admitted' -or $admission.runtimeRoot -ine $root -or
        [string]::IsNullOrWhiteSpace($admission.authority) -or
        [string]::IsNullOrWhiteSpace($admission.reference) -or
        [string]::IsNullOrWhiteSpace($admission.provenance)) {
        throw 'I01: runtime not admitted for this profile and location'
    }
    if ($admission.version -cnotmatch '^3\.13\.(0|[1-9][0-9]*)$') { throw 'I01: incompatible runtime version' }
    $files = @(Assert-FileSet $root $admission.files 'I01: runtime')
    foreach ($binary in 'python.exe', 'python313.dll') {
        if ($binary -notin $files) { throw 'I01: missing CPython executable or DLL' }
        Assert-Amd64 (Join-Path $root $binary)
    }
    $executable = Join-Path $root 'python.exe'
    $probe = @'
import _imp, sys
if (sys.platform != 'win32' or sys.implementation.name != 'cpython'
    or sys.version_info[:2] != (3, 13) or sys.version_info.releaselevel != 'final'
    or '.cp313-win_amd64.pyd' not in _imp.extension_suffixes()
    or not sys._is_gil_enabled()):
    raise SystemExit('incompatible CPython ABI')
print('%d.%d.%d' % sys.version_info[:3], sys.executable, sys.prefix, sys.base_prefix, *sys.path, sep=chr(10))
'@
    $originalPath = $env:PATH
    Push-Location -LiteralPath $root
    try {
        $env:PATH = "$root;$([Environment]::GetFolderPath('System'))"
        $facts = @(& $executable -I -S -B -c $probe)
        if ($LASTEXITCODE -ne 0) { throw 'I01: incompatible runtime ABI or failed probe' }
    } finally {
        $env:PATH = $originalPath
        Pop-Location
    }
    if ($facts.Count -lt 5 -or $facts[0] -cne $admission.version -or
        $facts[1] -ine $executable -or $facts[2] -ine $root -or $facts[3] -ine $root) {
        throw 'I01: incompatible runtime version or private prefix'
    }
    foreach ($path in $facts[4..($facts.Count - 1)]) {
        if ($path -notmatch '^[a-z]:\\' -or
            !([IO.Path]::GetFullPath($path).TrimEnd('\') + '\').StartsWith("$root\", [StringComparison]::OrdinalIgnoreCase)) {
            throw 'I01: runtime imports outside its private directory'
        }
    }
}

try {
    $root = (Resolve-Path -LiteralPath $Package).Path.TrimEnd('\')
    if ((Get-Item -LiteralPath $root).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Package link refused' }
    $manifest = Read-AnchoredJson (Join-Path $root 'manifest.json') $ManifestSha256 'External manifest'
    if ($manifest.format -notin 1,2 -or $manifest.product -cne 'assess-teams' -or
        $manifest.profile -cne 'REF-WIN-01' -or $manifest.sourceCommit -cne $Source) {
        throw 'Incomplete or inconsistent package identity'
    }
    $legacy = $manifest.format -eq 1
    $marker = if ($legacy) { 'REFUSED.txt' } else { 'PREREQUISITES.txt' }
    $blockers = if ($legacy) { @('I01: corrected standard Windows x64 cp313 runtime not qualified') }
        else { @('I01: external runtime admission required', 'I03: Windows Server/MESS qualification pending') }
    $requirement = @{
        provisioning = 'customer'; implementation = 'CPython'; platform = 'win-amd64'
        abi = 'cp313'; gil = 'standard'; isolation = 'application-private'
    }
    if ($manifest.installable -cne $false -or
        ($manifest.blockers -join [char]10) -cne ($blockers -join [char]10)) {
        throw 'Unqualified runtime or altered prerequisite refused (I01)'
    }
    if ($legacy) {
        if ($null -ne $manifest.runtime) { throw 'Unqualified runtime refused (I01)' }
    } else {
        if (@($manifest.runtime.PSObject.Properties).Count -ne $requirement.Count) {
            throw 'I01: invalid external runtime prerequisite'
        }
        foreach ($name in $requirement.Keys) {
            if ($manifest.runtime.$name -cne $requirement[$name]) { throw 'I01: invalid external runtime prerequisite' }
        }
    }
    if (@($manifest.targetRequires).Count -ne 0) { throw 'Network/Node/Docker requirement refused' }
    if (-not $manifest.version -or $manifest.sourceTree -notmatch '^[a-f0-9]{40}$' -or
        @($manifest.sourceFiles).Count -eq 0 -or @($manifest.components).Count -ne 19) {
        throw 'Incomplete component or source provenance'
    }
    $declared = @(Assert-FileSet $root $manifest.files 'package' 'manifest.json')
    $required = @('LICENSE', 'NOTICE', $marker, 'backend/manage.py', 'backend/config/wsgi.py',
        'backend/config/installation.schema.json', 'web/manifest.json', 'python/requirements.txt',
        'hosting/caddy/caddy.exe', 'hosting/caddy/LICENSE', 'hosting/caddy/Go-LICENSE',
        'hosting/caddy/manifest.json', 'web/static/swagger-ui/NOTICE', 'verification/verify-package.ps1')
    foreach ($path in $required) {
        if ($path -cnotin $declared) { throw 'Required component missing' }
    }
    foreach ($entry in $manifest.sourceFiles) {
        $file = @($manifest.files | Where-Object { $_.path -ceq $entry.path })
        if ($file.Count -ne 1 -or $file[0].sha256 -cne $entry.sha256) { throw 'Source payload mismatch' }
    }
    if ($IntegrityOnly) { Write-Host ('PASS package integrity: {0} files' -f $declared.Count) }
    else {
        if ($legacy) { throw 'I01: legacy candidate refused for installation' }
        Assert-Runtime $root
        Write-Host 'PASS prerequisite preflight; target qualification pending'
    }
    exit 0
} catch {
    Write-Error ('REFUS ' + $_.Exception.Message) -ErrorAction Continue
    exit 1
}
