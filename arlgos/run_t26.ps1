# Run from C:\arlgos_lab\Unicorn. The worker survives closing the progress window.
param(
    [ValidateSet('train','test','collect')][string]$Stage = 'train',
    [string[]]$Nets = @('grid_network_5_5','arterial_network_4_4'),
    [ValidateSet('default','graphln','iql','pressure')][string[]]$Variants = @('iql','pressure'),
    [string]$Python = 'C:\Users\islam\miniconda3\envs\arlgos_unicorn_libsumo\python.exe',
    [switch]$DryRun, [switch]$Foreground, [switch]$NoWindow
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $root
if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) { throw "Missing Python executable: $Python" }
if ($Stage -eq 'test' -and (($Variants -join ',') -ne 'iql,pressure' -or
    ($Nets -join ',') -ne 'grid_network_5_5,arterial_network_4_4')) { throw 'Use -Stage test with default settings.' }
foreach ($net in $Nets) {
    if ($net -notmatch '^[a-z]+_network_[0-9_]+$' -or -not (Test-Path -LiteralPath "maps\$net")) { throw "Invalid network: $net" }
}
$env:PYTHONPATH = ''
$env:PYTHONIOENCODING = 'utf-8'
$cli = @('-u', 'arlgos\t26_lab.py', $Stage, '--nets') + $Nets + @('--variants') + $Variants
if ($DryRun) {
    & $Python @cli --dry-run
    if ($LASTEXITCODE) { throw 'Invalid queue' }
    return
}
New-Item -ItemType Directory -Force logs | Out-Null
$log = Join-Path $root 'logs\t26_queue.log'
if (-not $Foreground -and $Stage -ne 'collect') {
    $cmd = "& '" + $PSCommandPath.Replace("'", "''") + "' -Foreground -Stage $Stage -Python '" +
        $Python.Replace("'", "''") + "' -Nets " + ($Nets -join ',') + ' -Variants ' + ($Variants -join ',')
    $encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($cmd))
    $job = Start-Process powershell.exe -WindowStyle Hidden -WorkingDirectory $root -PassThru -ArgumentList @(
        '-NoProfile','-ExecutionPolicy','Bypass','-EncodedCommand',$encoded)
    Write-Host "Worker PID $($job.Id). Check $log for progress or errors."
    if (-not $NoWindow) {
        $watch = "Set-Location -LiteralPath '$($root.Replace("'","''"))'; while (Get-Process -Id $($job.Id) -ErrorAction SilentlyContinue) { Clear-Host; Get-Content logs\t26_queue.log -Tail 8 -ErrorAction SilentlyContinue; Get-ChildItem logs\t26_*.train.log | Sort-Object LastWriteTime -Descending | Select-Object -First 3 | ForEach-Object { Write-Host `$_.Name; Get-Content `$_.FullName -Tail 2 }; Start-Sleep 30 }; Get-Content logs\t26_queue.log -Tail 8"
        Start-Process powershell.exe -ArgumentList @('-NoProfile','-NoExit','-Command',$watch)
    }
    return
}
# Windows releases the exclusive handle on worker exit. Never kill a shared lab process.
try {
    $guard = [IO.File]::Open((Join-Path $root 'logs\t26.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
} catch {
    Add-Content $log "Could not acquire the T26 lock. Check for an active queue."
    throw
}
try {
    $other = Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
        $_.CommandLine -match 't26_lab\.py|driver_arlgos\.py.*--name\s+t26_|eval_arlgos\.py.*t26_'
    }
    if ($other) { throw 'A T26 process is already active. Check the logs.' }
    Add-Type -Namespace T26 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
    [T26.Power]::SetThreadExecutionState(2147483649) | Out-Null
    $ErrorActionPreference = 'Continue'
    & $Python @cli 2>&1 | ForEach-Object { Write-Host "$_"; Add-Content -Encoding utf8 $log "$_" }
    $code = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($code -ne 0) { throw "T26 $Stage failed with exit $code. See logs\t26_*.log" }
} catch {
    Add-Content -Encoding utf8 $log "$(Get-Date) $_"
    throw
} finally {
    $guard.Dispose()
    if ('T26.Power' -as [type]) { [T26.Power]::SetThreadExecutionState(2147483648) | Out-Null }
}
