function Get-O08Item([string]$Path) {
    if ($Path -notmatch '^[a-z]:\\' -or $Path.Substring(2).Contains(':') -or
        [IO.Path]::GetFullPath($Path) -cne $Path) { throw 'O08_UNSAFE_PATH' }
    $item = Get-Item -LiteralPath $Path -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'O08_UNSAFE_PATH' }
    $item
}

function Read-O08Anchor([string]$Path, [string]$Sha256) {
    $item = Get-O08Item $Path
    if ($item.PSIsContainer) { throw 'O08_ANCHOR_REQUIRED' }
    $bytes = [IO.File]::ReadAllBytes($Path)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { $actual = [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-', '') }
    finally { $sha.Dispose() }
    if ($actual -ine $Sha256) { throw 'O08_ANCHOR_MISMATCH' }
    [Text.UTF8Encoding]::new($false, $true).GetString($bytes) | ConvertFrom-Json
}

function Assert-O08Window($Decision) {
    $from = [DateTimeOffset]::ParseExact($Decision.windowStartUtc, 'yyyy-MM-ddTHH:mm:ssZ',
        [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AssumeUniversal)
    $until = [DateTimeOffset]::ParseExact($Decision.windowEndUtc, 'yyyy-MM-ddTHH:mm:ssZ',
        [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AssumeUniversal)
    $now = [DateTimeOffset]::UtcNow
    if ($now -lt $from -or $now -ge $until) { throw 'O08_MAINTENANCE_WINDOW' }
}

function Assert-O08Placement($Decision, $ExternalPaths) {
    $root = $Decision.runtimeRoot
    $paths = @([IO.Path]::GetDirectoryName($Decision.bundle), $Decision.source.control,
        $Decision.clone.control) + @($ExternalPaths)
    foreach ($instance in @($Decision.source, $Decision.clone)) {
        $config = Read-O08Anchor $instance.configuration $instance.configurationSha256
        $paths += @($instance.configuration, $config.sqlite.file, $config.http.certificate_file,
            $config.http.private_key_file)
        $paths += @($config.secrets.PSObject.Properties.Value)
        $paths += @($config.paths.PSObject.Properties | Where-Object Name -ne 'runtime' |
            ForEach-Object Value)
    }
    foreach ($path in $paths) {
        if ($path -notmatch '^[a-z]:\\' -or [IO.Path]::GetFullPath($path) -cne $path) {
            throw 'O08_UNSAFE_PATH'
        }
        if ("$path\".StartsWith("$root\", [StringComparison]::OrdinalIgnoreCase) -or
            "$root\".StartsWith("$path\", [StringComparison]::OrdinalIgnoreCase)) {
            throw 'DESTINATION_NOT_ISOLATED'
        }
    }
}

function Get-O08Readers($Decision) {
    $operator = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($operator)
    if ($operator.User.Value -eq 'S-1-5-18' -or
        $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'O08_ELEVATED_OPERATOR'
    }
    $sids = @($operator.User.Value)
    foreach ($instance in @($Decision.source, $Decision.clone)) {
        $config = Read-O08Anchor $instance.configuration $instance.configurationSha256
        if ($config.paths.runtime -cne $Decision.runtimeRoot) { throw 'O08_RUNTIME_PATH_MISMATCH' }
        $account = [Security.Principal.NTAccount]::new($config.services.account)
        $sid = $account.Translate([Security.Principal.SecurityIdentifier]).Value
        if ($sid -notmatch '^S-1-5-21-(\d+-){3}\d+$') { throw 'O08_RUNTIME_IDENTITY' }
        $sids += $sid
    }
    $sids | Select-Object -Unique
}

function Assert-O08Acl($Item, [string[]]$Readers, [bool]$Root) {
    $acl = Get-Acl -LiteralPath $Item.FullName
    $descriptor = [Security.AccessControl.RawSecurityDescriptor]::new(
        $acl.GetSecurityDescriptorBinaryForm(), 0)
    if (($Root -and !$acl.AreAccessRulesProtected) -or $null -eq $descriptor.DiscretionaryAcl) {
        throw 'O08_RUNTIME_ACL'
    }
    $rx = 0x001200A9  # FileSystemRights.ReadAndExecute plus Synchronize
    $required = 0x000200A9
    $owners = 'S-1-3-4'
    $system = 'S-1-5-18'
    $allowed = @{}
    foreach ($ace in $descriptor.DiscretionaryAcl) {
        if ($ace -isnot [Security.AccessControl.CommonAce] -or $ace.IsCallback) {
            throw 'O08_RUNTIME_ACL'
        }
        $sid = $ace.SecurityIdentifier.Value
        $inheritOnly = [int]$ace.AceFlags -band [int][Security.AccessControl.AceFlags]::InheritOnly
        if ($ace.AceQualifier -eq 'AccessDenied') {
            if (!$inheritOnly -and ($ace.AccessMask -band $required)) { throw 'O08_RUNTIME_ACL' }
            continue
        }
        if ($ace.AceQualifier -ne 'AccessAllowed' -or
            ($sid -ne $system -and (($ace.AccessMask -band (-bnot $rx)) -or
                ($sid -ne $owners -and $sid -notin $Readers)))) {
            throw 'O08_RUNTIME_ACL'
        }
        if (!$inheritOnly) { $allowed[$sid] = $allowed[$sid] -bor $ace.AccessMask }
    }
    if ($descriptor.Owner.Value -ne $system -and !$allowed.ContainsKey($owners)) {
        throw 'O08_RUNTIME_ACL'
    }
    foreach ($sid in $Readers) {
        if (($allowed[$sid] -band $required) -ne $required) { throw 'O08_RUNTIME_ACL' }
    }
}

function Lock-O08Runtime($Decision, [string[]]$Readers, $Handles) {
    $runtime = Get-O08Item $Decision.runtimeRoot
    $drive = [IO.DriveInfo]::new($runtime.PSDrive.Root)
    if (!$runtime.PSIsContainer -or $drive.DriveType -ne 'Fixed' -or $drive.DriveFormat -ne 'NTFS' -or
        !$runtime.Parent) { throw 'O08_RUNTIME_VOLUME' }

    # Keep DELETE_CHILD on an ancestor from allowing runtime replacement.
    for ($ancestor = $runtime.Parent; $ancestor -and $ancestor.Parent; $ancestor = $ancestor.Parent) {
        $null = Get-O08Item $ancestor.FullName
        $Handles.Add([AssessO08Handle]::Open($ancestor.FullName, $false))
    }
    $remaining = [Collections.Generic.Stack[IO.FileSystemInfo]]::new()
    $remaining.Push($runtime)
    while ($remaining.Count) {
        $item = $remaining.Pop()
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'O08_UNSAFE_PATH' }
        Assert-O08Acl $item $Readers ($item.FullName -ieq $runtime.FullName)
        $Handles.Add([AssessO08Handle]::Open($item.FullName, $true))
        if ($item.PSIsContainer) {
            foreach ($child in Get-ChildItem -LiteralPath $item.FullName -Force) { $remaining.Push($child) }
        }
    }
}
