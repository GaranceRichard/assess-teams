[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('register', 'snapshot', 'enable', 'disable', 'run', 'ports', 'rebind')][string]$Action,
    [Parameter(Mandatory)][string]$PlanFile,
    [string]$Component,
    [string]$NextPlan
)

$ErrorActionPreference = 'Stop'
$plan = Get-Content -LiteralPath $PlanFile -Raw -Encoding UTF8 | ConvertFrom-Json
$service = New-Object -ComObject Schedule.Service
$service.Connect()
$folder = $service.GetFolder('\')
$tasks = $plan.tasks.PSObject.Properties

function Get-AccountSid([string]$Account) {
    if ($Account -match '^S-1-') { return $Account }
    return ([Security.Principal.NTAccount]::new($Account)).Translate(
        [Security.Principal.SecurityIdentifier]
    ).Value
}

function New-Definition($spec) {
    $definition = $service.NewTask(0)
    $definition.RegistrationInfo.Description = 'Assess Teams REF-WIN-01'
    $definition.Principal.UserId = Get-AccountSid $spec.account
    $definition.Principal.LogonType = 1
    $definition.Principal.RunLevel = 0
    $settings = $definition.Settings
    $settings.Enabled = $false
    $settings.MultipleInstances = 2
    $settings.AllowHardTerminate = $false
    $settings.ExecutionTimeLimit = 'PT0S'
    $settings.StartWhenAvailable = $false
    $settings.DisallowStartIfOnBatteries = $false
    $settings.StopIfGoingOnBatteries = $false
    $process = $definition.Actions.Create(0)
    $process.Path = $spec.executable
    $process.Arguments = $spec.arguments
    $process.WorkingDirectory = $spec.directory
    if ($spec.interval) {
        $trigger = $definition.Triggers.Create(1)
        $trigger.Repetition.Interval = $spec.interval
    } elseif ($spec.boundary) {
        $trigger = $definition.Triggers.Create(2)
        $trigger.DaysInterval = 1
    }
    if ($spec.boundary) { $trigger.StartBoundary = $spec.boundary }
    return $definition
}

function Register-Components {
    $accounts = @{}
    $appSid = Get-AccountSid $plan.tasks.api.account
    $webSid = Get-AccountSid $plan.tasks.frontend.account
    if ($appSid -eq $webSid) { throw 'Identites API et frontal identiques.' }
    $administrators = @(Get-LocalGroupMember -SID S-1-5-32-544 | ForEach-Object { $_.SID.Value })
    foreach ($item in $tasks) {
        $account = $item.Value.account
        if ($accounts.ContainsKey($account)) { continue }
        $sid = Get-AccountSid $account
        if ($sid -in $administrators -or $sid -in @('S-1-5-18', 'S-1-5-19', 'S-1-5-20')) {
            throw 'Identite de service privilegiee ou systeme refusee.'
        }
        $credential = Get-Credential -UserName $account -Message 'Identite du composant Assess Teams'
        if (!$credential -or (Get-AccountSid $credential.UserName) -ne $sid) {
            throw 'Identite de tache refusee.'
        }
        $accounts[$account] = $credential
    }
    $created = [Collections.Generic.List[string]]::new()
    try {
        foreach ($item in $tasks) {
            $spec = $item.Value
            $credential = $accounts[$spec.account]
            $folder.RegisterTaskDefinition(
                $spec.name, (New-Definition $spec), 2, $credential.UserName,
                $credential.GetNetworkCredential().Password, 1, $null
            ) | Out-Null
            $created.Add($spec.name)
        }
    } catch {
        foreach ($name in $created) { $folder.DeleteTask($name, 0) }
        throw 'Enregistrement des taches refuse. Verifier les droits et les noms preexistants.'
    }
}

function Open-Component($spec) {
    $task = $folder.GetTask($spec.name)
    $definition = $task.Definition
    $program = $definition.Actions.Item(1)
    $settings = $definition.Settings
    if ($definition.Actions.Count -ne 1 -or $program.Type -ne 0 -or
        $program.Path -cne $spec.executable -or $program.Arguments -cne $spec.arguments -or
        $program.WorkingDirectory -cne $spec.directory -or
        (Get-AccountSid $definition.Principal.UserId) -ne (Get-AccountSid $spec.account) -or
        $definition.Principal.LogonType -ne 1 -or $definition.Principal.RunLevel -ne 0 -or
        $settings.MultipleInstances -ne 2 -or $settings.AllowHardTerminate -or
        $settings.StartWhenAvailable -or $settings.RestartCount -ne 0 -or
        [Xml.XmlConvert]::ToTimeSpan($settings.ExecutionTimeLimit).Ticks -ne 0) {
        throw 'Definition de tache divergente.'
    }
    $triggerCount = [int][bool]$spec.boundary
    if ($definition.Triggers.Count -ne $triggerCount) { throw 'Nombre de declencheurs divergent.' }
    if ($triggerCount) {
        $trigger = $definition.Triggers.Item(1)
        if (!$trigger.Enabled -or $trigger.EndBoundary) {
            throw 'Plage du declencheur divergente.'
        }
        if ($spec.interval) {
            if ($trigger.Type -ne 1 -or $trigger.Repetition.Duration -or
                $trigger.StartBoundary -notmatch '(Z|[+-][0-9]{2}:[0-9]{2})$' -or
                [DateTimeOffset]::Parse($trigger.StartBoundary) -ne
                [DateTimeOffset]::Parse($spec.boundary) -or
                [Xml.XmlConvert]::ToTimeSpan($trigger.Repetition.Interval) -ne
                [Xml.XmlConvert]::ToTimeSpan($spec.interval)) {
                throw 'Intervalle du declencheur divergent.'
            }
        } elseif ($trigger.Type -ne 2 -or $trigger.DaysInterval -ne 1 -or $trigger.StartBoundary -ne $spec.boundary) {
            throw 'Declencheur quotidien divergent.'
        }
    }
    return $task
}

function Format-TaskTime([datetime]$Time) {
    if ($Time.Year -ge 2000) { return $Time.ToUniversalTime().ToString('o') }
    return $null
}

if ($Action -eq 'ports') {
    $network = [Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties()
    $occupied = @($network.GetActiveTcpListeners() | Where-Object {
        $_.Port -in @($plan.apiPort, $plan.frontendPort)
    }).Count -gt 0
    @{occupied = $occupied} | ConvertTo-Json -Compress
    return
}
if ($Action -eq 'register') {
    Register-Components
    return
}
if ($Action -eq 'rebind') {
    . (Join-Path $PSScriptRoot 'upgrade_scheduler.ps1')
    try { Update-ComponentActions $NextPlan }
    catch { throw 'Modification des actions refusee. Laisser les taches desactivees.' }
    return
}
if ($Action -eq 'snapshot') {
    $snapshot = [ordered]@{}
    foreach ($item in $tasks) {
        $task = Open-Component $item.Value
        $snapshot[$item.Name] = @{
            enabled = $task.Enabled
            active = $task.GetInstances(0).Count
            lastRun = Format-TaskTime $task.LastRunTime
            nextRun = Format-TaskTime $task.NextRunTime
            code = $task.LastTaskResult
        }
    }
    $snapshot | ConvertTo-Json -Compress
    return
}
$spec = $plan.tasks.$Component
$task = Open-Component $spec
switch ($Action) {
    'enable' { $task.Enabled = $true }
    'disable' { $task.Enabled = $false }
    'run' { $task.Run($null) | Out-Null }
}
