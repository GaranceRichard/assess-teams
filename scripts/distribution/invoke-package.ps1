param(
    [Parameter(Mandatory)][string]$Verifier,
    [Parameter(Mandatory)][string]$Source,
    [Parameter(Mandatory)][string]$ManifestSha256,
    [Parameter(Mandatory)][string]$Runtime,
    [Parameter(Mandatory)][string]$RuntimeAdmission,
    [Parameter(Mandatory)][string]$RuntimeAdmissionSha256,
    [Parameter(Mandatory)]
    [ValidateSet('plan', 'install', 'initialize', 'diagnose', 'cycle', 'upgrade', 'rollback')]
    [string]$Tool,
    [string[]]$ToolArguments = @()
)

$ErrorActionPreference = 'Stop'
$package = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).ProviderPath
$trusted = (Resolve-Path -LiteralPath $Verifier).ProviderPath
$shell = Join-Path $env:SystemRoot 'System32/WindowsPowerShell/v1.0/powershell.exe'
$null = & $shell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $trusted `
    -Package $package -Source $Source -ManifestSha256 $ManifestSha256 -Runtime $Runtime `
    -RuntimeAdmission $RuntimeAdmission -RuntimeAdmissionSha256 $RuntimeAdmissionSha256
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$runtimeRoot = (Resolve-Path -LiteralPath $Runtime).ProviderPath
$python = Join-Path $runtimeRoot 'python.exe'
$runner = Join-Path $PSScriptRoot 'package_tool.py'
$previousPath = $env:PATH
Push-Location -LiteralPath $runtimeRoot
try {
    $env:PATH = "$runtimeRoot;$([Environment]::GetFolderPath('System'))"
    & $python -I -S -B $runner ($Tool.ToLowerInvariant()) @ToolArguments
    $result = $LASTEXITCODE
} finally {
    $env:PATH = $previousPath
    Pop-Location
}
exit $result