# Rebind existing REF-WIN-01 tasks with their current principals, ACLs and triggers.
function Update-ComponentActions([string]$NextPlan) {
    $next = Get-Content -LiteralPath $NextPlan -Raw -Encoding UTF8 | ConvertFrom-Json
    $registered = @{}
    $credentials = @{}
    foreach ($item in $tasks) {
        $old = $item.Value
        $new = $next.tasks.($item.Name)
        $task = Open-Component $old
        if ($task.Enabled -or $task.GetInstances(0).Count -or
            $new.name -cne $old.name -or $new.account -cne $old.account -or
            $new.boundary -cne $old.boundary -or $new.interval -cne $old.interval) {
            throw 'Perimetre ou arret des taches divergent.'
        }
        $registered[$item.Name] = $task
    }
    foreach ($item in $tasks) {
        $account = $item.Value.account
        if ($credentials.ContainsKey($account)) { continue }
        $credential = Get-Credential -UserName $account -Message 'Mise a jour des taches Assess Teams'
        if (!$credential -or (Get-AccountSid $credential.UserName) -ne (Get-AccountSid $account)) {
            throw 'Identite de tache refusee.'
        }
        $credentials[$account] = $credential
    }
    foreach ($item in $tasks) {
        $spec = $next.tasks.($item.Name)
        $definition = $registered[$item.Name].Definition
        $definition.Settings.Enabled = $false
        $program = $definition.Actions.Item(1)
        $program.Path = $spec.executable
        $program.Arguments = $spec.arguments
        $program.WorkingDirectory = $spec.directory
        $credential = $credentials[$spec.account]
        # TASK_UPDATE | TASK_DISABLE | TASK_DONT_ADD_PRINCIPAL_ACE | TASK_IGNORE_REGISTRATION_TRIGGERS
        $folder.RegisterTaskDefinition(
            $spec.name, $definition, 60, $credential.UserName,
            $credential.GetNetworkCredential().Password, 1, $null
        ) | Out-Null
        $task = Open-Component $spec
        if ($task.Enabled -or $task.GetInstances(0).Count) { throw 'Tache active apres modification.' }
    }
}
