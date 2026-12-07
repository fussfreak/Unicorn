# =============================================================================
#  run_t24_probes.ps1  --  T24 laptop probes, one after another (ROADMAP T24, docs/T24.md)
#
#  Each probe is the first -StopAfter episodes of a normal 1500-episode run (same cosine
#  schedule, same seeds): driver_arlgos.py --episodes 1500 --stop_after N. Validation never
#  changes training, so a probe's curve is an exact prefix of the full run, and the lab PC can
#  finish it with --resume.
#
#  Runs unattended, ONE process at a time (the laptop runs hot):
#    * starts itself again as a hidden background process; closing any window stops nothing
#    * Windows is kept awake while the queue runs
#    * a visible window shows the running probe's last log lines every 30 s
#    * a crashed probe is resumed from latest.pt (up to 2 times); a probe that passes its
#      wall-time cap is stopped (state saved every 5 episodes) and the queue moves on
#    * safe to re-run: finished probes are skipped
#
#    .\arlgos\run_t24_probes.ps1              # the queue below
#    .\arlgos\run_t24_probes.ps1 -Stop        # stop the queue and the running probe
# =============================================================================
param(
    [switch]$Worker,
    [switch]$Stop,
    [switch]$NoWindow,
    [string]$Python = "C:\Users\DELL\miniconda3\envs\unicorn_libsumo\python.exe"
)
$ErrorActionPreference = 'Stop'
$fork = Split-Path $PSScriptRoot -Parent
Set-Location $fork
New-Item -ItemType Directory -Force "logs" | Out-Null
$queueLog = "logs\t24_probes.queue.log"

# name, net, seed, stop_after, val_every, cap (minutes), extra flags
$Probes = @(
    @{ Name = 't24p_graph_cologne_network_8_seed1';       Net = 'cologne_network_8'; Seed = 1; StopAfter = 500; ValEvery = 50; Cap = 120;
       Extra = @('--mixer', 'graph') },
    @{ Name = 't24p_graphln_grid_network_4_4_seed3';      Net = 'grid_network_4_4';  Seed = 3; StopAfter = 150; ValEvery = 25; Cap = 125;
       Extra = @('--mixer', 'graph', '--norm', 'layer') },
    @{ Name = 't24p_graphmove_cologne_network_8_seed1';   Net = 'cologne_network_8'; Seed = 1; StopAfter = 500; ValEvery = 50; Cap = 120;
       Extra = @('--mixer', 'graph', '--phase_head', 'movement') },
    @{ Name = 't24p_graphlnmove_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 500; ValEvery = 50; Cap = 120;
       Extra = @('--mixer', 'graph', '--norm', 'layer', '--phase_head', 'movement') }
)

function Say($m) {
    $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $m
    Write-Host $line
    try { Add-Content $queueLog $line } catch { }          # a reader holding the file never stops the queue
}
function ProbeProcs($name) {
    @(Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
      Where-Object { $_.CommandLine -match 'driver_arlgos\.py' -and $_.CommandLine -match ("--name\s+" + [regex]::Escape($name) + "(\s|$)") })
}
function QueueProcs {
    @(Get-CimInstance Win32_Process -Filter "Name = 'powershell.exe'" |
      Where-Object { $_.CommandLine -match 'run_t24_probes\.ps1' -and $_.CommandLine -match '-Worker' -and $_.ProcessId -ne $PID })
}

if ($Stop) {
    foreach ($q in (QueueProcs)) { Stop-Process -Id $q.ProcessId -Force; Say "stopped the queue (pid $($q.ProcessId))" }
    foreach ($p in $Probes) { foreach ($x in (ProbeProcs $p.Name)) { Stop-Process -Id $x.ProcessId -Force; Say "stopped $($p.Name); re-run to resume" } }
    return
}

if (-not $Worker) {
    if (@(QueueProcs).Count -gt 0) { Write-Host "The T24 probe queue is already running."; return }
    Start-Process powershell -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$PSCommandPath`"", "-Worker" `
        -WindowStyle Hidden | Out-Null
    if (-not $NoWindow) {
        $watch = "Set-Location '$fork'; `$host.UI.RawUI.WindowTitle = 'T24 probes (closing this window stops nothing)'; " +
                 "while (`$true) { Clear-Host; Get-Date -Format 'yyyy-MM-dd HH:mm:ss'; Get-Content 'logs\t24_probes.queue.log' -Tail 8 -ErrorAction SilentlyContinue; " +
                 "`$l = Get-ChildItem 'logs\t24p_*.log' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1; " +
                 "if (`$l) { Write-Host ''; Write-Host `$l.Name -ForegroundColor Cyan; Get-Content `$l.FullName -Tail 6 } ; Start-Sleep 30 }"
        Start-Process powershell -ArgumentList "-NoProfile", "-Command", $watch | Out-Null
    }
    Write-Host "T24 probe queue started in the background; progress: logs\t24_probes.queue.log"
    return
}

$env:PYTHONPATH = ''
$env:PYTHONIOENCODING = 'utf-8'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:SUMO_HOME = (& $Python -c "import sumo; print(sumo.SUMO_HOME)").Trim()
$env:UNICORN_LIBSUMO = '1'
$env:UNICORN_DEMAND = 'published'
$env:UNICORN_FCD = '0'

Add-Type -Namespace Win32 -Name Power -MemberDefinition `
    '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
[Win32.Power]::SetThreadExecutionState(2147483649) | Out-Null   # CONTINUOUS | SYSTEM_REQUIRED
try {
    foreach ($p in $Probes) {
        $runDir = Join-Path "Train_MATSC" $p.Name
        $marker = Join-Path $runDir "probe_done.json"
        if (Test-Path $marker) { Say "skip $($p.Name): finished"; continue }
        $log = "logs\$($p.Name).log"
        $t0 = Get-Date
        $attempt = 0
        while ($true) {
            $a = @("-u", "driver_arlgos.py", "--net", $p.Net, "--seed", $p.Seed, "--episodes", 1500, "--name", $p.Name,
                   "--stop_after", $p.StopAfter, "--val_every", $p.ValEvery) + $p.Extra
            if (Test-Path (Join-Path $runDir "model\latest.pt")) { $a += "--resume" }
            elseif (Test-Path $runDir) { Remove-Item -Recurse -Force $runDir }
            Say ("start {0} (attempt {1}): {2}" -f $p.Name, ($attempt + 1), ($a -join ' '))
            $cmd = '/c ""{0}" {1} >> "{2}" 2>&1"' -f $Python, ($a -join ' '), $log
            $proc = Start-Process -FilePath "cmd.exe" -ArgumentList $cmd -WorkingDirectory $fork -WindowStyle Hidden -PassThru
            $capped = $false
            while (-not $proc.HasExited) {
                Start-Sleep 20
                if (((Get-Date) - $t0).TotalMinutes -gt $p.Cap) {
                    foreach ($x in (ProbeProcs $p.Name)) { Stop-Process -Id $x.ProcessId -Force }
                    $capped = $true
                    Start-Sleep 5
                    break
                }
            }
            $minutes = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
            $latest = Select-String -Path $log -Pattern '^EP (\d+)/' -ErrorAction SilentlyContinue | Select-Object -Last 1
            $reached = if ($latest) { [int]$latest.Matches[0].Groups[1].Value + 1 } else { 0 }
            if ($capped) {
                Say "capped $($p.Name) after $minutes min at episode $reached (cap $($p.Cap) min)"
                Set-Content $marker ("{{`"status`": `"capped`", `"episodes`": {0}, `"minutes`": {1}}}" -f $reached, $minutes)
                break
            }
            if ($reached -ge $p.StopAfter) {
                Say "done $($p.Name): $reached episodes in $minutes min"
                Set-Content $marker ("{{`"status`": `"done`", `"episodes`": {0}, `"minutes`": {1}}}" -f $reached, $minutes)
                break
            }
            $attempt++
            if ($attempt -gt 2) {
                Say "gave up on $($p.Name) after $attempt crashes at episode $reached; see $log"
                Set-Content $marker ("{{`"status`": `"crashed`", `"episodes`": {0}, `"minutes`": {1}}}" -f $reached, $minutes)
                break
            }
            Say "$($p.Name) stopped at episode $reached; resuming"
        }
    }
    Say "queue finished"
}
finally {
    [Win32.Power]::SetThreadExecutionState(2147483648) | Out-Null
}
