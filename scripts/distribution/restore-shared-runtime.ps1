[CmdletBinding()]
param(
    [string]$Verifier,
    [Parameter(Mandatory)][string]$Decision,
    [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$DecisionSha256,
    [Parameter(Mandatory)][string]$RuntimeAdmission,
    [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$RuntimeAdmissionSha256,
    [string[]]$RequiredFile = @(),
    [switch]$Recheck
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'restore_runtime_guard.ps1')
$handles = [Collections.Generic.List[IDisposable]]::new()
$reason = 'O08_DECISION_REFUSED'
$previousPath = $env:PATH
$pushed = $false
try {
    $selection = Read-O08Anchor $Decision $DecisionSha256
    if ($selection.format -ne 1 -or $selection.decision -cne 'o08-shared-runtime' -or
        $selection.runtimeAdmissionSha256 -cne $RuntimeAdmissionSha256 -or
        $selection.packageManifestSha256 -cnotmatch '^[a-f0-9]{64}$' -or
        $selection.sourceCommit -cnotmatch '^[a-f0-9]{40}$' -or
        $selection.toolsManifestSha256 -cnotmatch '^[a-f0-9]{64}$' -or
        $selection.toolsSourceCommit -cnotmatch '^[a-f0-9]{40}$') { throw $reason }
    Assert-O08Window $selection
    if (!(Test-Path -LiteralPath $RuntimeAdmission -PathType Leaf)) { throw 'O08_ADMISSION_REQUIRED' }
    $admission = Read-O08Anchor $RuntimeAdmission $RuntimeAdmissionSha256
    if ($admission.runtimeRoot -cne $selection.runtimeRoot) { throw 'O08_RUNTIME_PATH_MISMATCH' }
    $reason = 'O08_RUNTIME_GUARD_REFUSED'
    . (Join-Path $PSScriptRoot 'restore_runtime_handles.ps1')
    foreach ($file in @($Decision, $RuntimeAdmission, $selection.source.configuration,
            $selection.clone.configuration)) {
        $null = Get-O08Item $file
        $handles.Add([AssessO08Handle]::Open($file, $true))
    }
    $null = Read-O08Anchor $Decision $DecisionSha256
    $null = Read-O08Anchor $RuntimeAdmission $RuntimeAdmissionSha256
    $readers = @(Get-O08Readers $selection)
    Assert-O08Placement $selection (@($RequiredFile) + @($Decision, $RuntimeAdmission))
    Lock-O08Runtime $selection $readers $handles
    if ($Recheck) { exit 0 }

    $reason = 'O08_ADMISSION_OR_PACKAGE_REFUSED'
    $toolsPackage = (Get-Item -LiteralPath (Join-Path $PSScriptRoot '../..')).FullName
    $clone = Read-O08Anchor $selection.clone.configuration $selection.clone.configurationSha256
    $package = Join-Path $clone.paths.releases "$($selection.packageManifestSha256)/package"
    $trusted = (Get-O08Item $Verifier).FullName
    $shell = Join-Path $env:SystemRoot 'System32/WindowsPowerShell/v1.0/powershell.exe'
    if ([IO.Path]::GetFullPath($package) -ine $toolsPackage) {
        $null = & $shell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $trusted -IntegrityOnly -Package $toolsPackage -Source $selection.toolsSourceCommit -ManifestSha256 $selection.toolsManifestSha256
        if ($LASTEXITCODE -ne 0) { throw $reason }
    } elseif ($selection.sourceCommit -cne $selection.toolsSourceCommit -or
        $selection.packageManifestSha256 -cne $selection.toolsManifestSha256) { throw $reason }
    $null = & $shell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $trusted -Package $package -Source $selection.sourceCommit -ManifestSha256 $selection.packageManifestSha256 -Runtime $selection.runtimeRoot -RuntimeAdmission $RuntimeAdmission -RuntimeAdmissionSha256 $RuntimeAdmissionSha256
    if ($LASTEXITCODE -ne 0) { throw $reason }

    $reason = 'O08_RESTORE_REFUSED'
    Assert-O08Window $selection
    Push-Location -LiteralPath $selection.runtimeRoot
    $pushed = $true
    $env:PATH = "$($selection.runtimeRoot);$([Environment]::GetFolderPath('System'))"
    $python = Join-Path $selection.runtimeRoot 'python.exe'
    $entry = "import runpy,sys; sys.path.insert(0,sys.argv.pop(1)); runpy.run_module('installation_restore',run_name='__main__')"
    & $python -I -S -B -c $entry $PSScriptRoot $Decision $DecisionSha256 $RuntimeAdmission @RequiredFile
    exit $LASTEXITCODE
} catch {
    $code = $_.Exception.Message
    if ($code -cmatch '^O08_[A-Z_]+$' -or $code -ceq 'DESTINATION_NOT_ISOLATED') { $reason = $code }
    [Console]::Error.WriteLine("REFUSED $reason")
    exit 1
} finally {
    foreach ($handle in $handles) { $handle.Dispose() }
    $env:PATH = $previousPath
    if ($pushed) { Pop-Location }
}
