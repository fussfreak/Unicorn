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
       Extra = @('--mixer', 'graph', '--norm', 'layer', '--phase_head', 'movement') },
    # T24 round 2 (2026-12-09, laptop): is the collapse caused by a target network that moves too fast?
    # Paired on the laptop (machines are not step-identical): default vs default + a soft target that
    # averages about 400 steps (--target_tau 0.0025; the default hard-copies every 50 steps), Grid 4x4
    # seed 3 (the lab default gridlocked at episode 99). --ema never changes training, so the same run
    # also gives the averaged policy: val_queue = averaged weights, val_online = the online weights.
    @{ Name = 't24p_default_grid_network_4_4_seed3';      Net = 'grid_network_4_4';  Seed = 3; StopAfter = 100; ValEvery = 50; Cap = 130;
       Extra = @() },
    @{ Name = 't24p_tauema_grid_network_4_4_seed3';       Net = 'grid_network_4_4';  Seed = 3; StopAfter = 100; ValEvery = 50; Cap = 140;
       Extra = @('--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # no-harm check on a stable network, paired with t24p_graphmove_cologne_network_8_seed1 (best probe)
    @{ Name = 't24p_graphmovetauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 500; ValEvery = 50; Cap = 75;
       Extra = @('--mixer', 'graph', '--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # 15:23: the soft target alone cured the default's collapse (val 0.092 at ep 99 vs 1.919). Is LayerNorm still
    # needed? The lightest, fastest model (light mixer, no LayerNorm) + the stabilisers:
    @{ Name = 't24p_graphtauema_grid_network_4_4_seed3';   Net = 'grid_network_4_4'; Seed = 3; StopAfter = 125; ValEvery = 25; Cap = 170;
       Extra = @('--mixer', 'graph', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # the stabilisers on top of the recommended architecture, paired with t24p_graphln_grid_network_4_4_seed3
    # 18:04: on Grid 4x4 the default mixer + stabilisers learned fastest (0.092 at ep 99). Does the default mixer also
    # win on a heterogeneous network? Paired with t24p_graphmovetauema_cologne_network_8_seed1 (light mixer).
    # (2026-12-11: moved first; it never ran on 12-09.)
    @{ Name = 't24p_movetauema_cologne_network_8_seed1';  Net = 'cologne_network_8'; Seed = 1; StopAfter = 500; ValEvery = 50; Cap = 100;
       Extra = @('--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # ---- T24 round 3 (2026-12-11): CREDIT ASSIGNMENT. QMIX learns from the MEAN reward of all junctions, so one
    # junction's own effect is ~1/J of its target (J = 16-30 on the losing networks). IQL (existing --algo iql) drops
    # the mixer: each junction learns from its own reward, same reward values, and is the lightest model (33 k
    # parameters on Grid 4x4). Paired with t24p_tauema_grid... (QMIX, same seed, same stabilisers) and
    # t24p_movetauema_cologne... / t24p_graphmovetauema_cologne...
    @{ Name = 't24p_iqltauema_grid_network_4_4_seed3'; Net = 'grid_network_4_4'; Seed = 3; StopAfter = 100; ValEvery = 50; Cap = 120;
       Extra = @('--algo', 'iql', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_iqlmovetauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 500; ValEvery = 50; Cap = 100;
       Extra = @('--algo', 'iql', '--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # 2026-12-12 02:25: IQL + stabilisers gave Grid 4x4 seed 3 val 0.0585 / 0.0569 (ep 49 / 99), half of QMIX's.
    # Does it hold on another seed (seed 2: the lab default collapsed at ep 149) and later in training?
    @{ Name = 't24p_iqltauema_grid_network_4_4_seed2'; Net = 'grid_network_4_4'; Seed = 2; StopAfter = 100; ValEvery = 50; Cap = 120;
       Extra = @('--algo', 'iql', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # the hybrid: QMIX loss + 0.5 x each junction's own TD loss (--local_td, new flag; 0.5 fixed before any result,
    # so the mixer's team target stays the main signal). Paired with the same QMIX + stabiliser probes.
    @{ Name = 't24p_localtauema_grid_network_4_4_seed3'; Net = 'grid_network_4_4'; Seed = 3; StopAfter = 100; ValEvery = 50; Cap = 120;
       Extra = @('--local_td', '0.5', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_localmovetauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 500; ValEvery = 50; Cap = 100;
       Extra = @('--local_td', '0.5', '--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_iqltauema_grid_network_4_4_seed3'; Net = 'grid_network_4_4'; Seed = 3; StopAfter = 250; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_250.json';
       Extra = @('--algo', 'iql', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # 2026-12-12 08:40: IQL is the lead candidate (Grid 4x4 0.057 / 0.059 on 2 seeds, Cologne8 0.152). Before the
    # QMIX extensions: (a) a second Cologne8 seed, (b) IQL without the movement head (is the head needed once each
    # junction learns from its own queue?), (c) IQL Cologne8 seed 1 continued to 1000 (late stability, heterogeneous).
    @{ Name = 't24p_iqlmovetauema_cologne_network_8_seed2'; Net = 'cologne_network_8'; Seed = 2; StopAfter = 500; ValEvery = 50; Cap = 100;
       Extra = @('--algo', 'iql', '--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_iqltauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 500; ValEvery = 50; Cap = 100;
       Extra = @('--algo', 'iql', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_iqlmovetauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 1000; ValEvery = 50; Cap = 100;
       Extend = $true; Marker = 'probe_done_1000.json';
       Extra = @('--algo', 'iql', '--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # ---- T24 round 4 (2026-12-18, overnight): IQL fails on the busy networks (lab group 2). Does spreading each
    # junction's TD target to its neighbours (--nb_reward, MA2C's spatial discount) make it care about the queues
    # it sends downstream? Arterial 4x4 (IQL settles by episode 50 on the lab PC), 100 episodes, then Grid 5x5.
    # --val_flow also records the vehicles still waiting to enter the network (blocked demand).
    @{ Name = 't24p_iqltauema_arterial_network_4_4_seed1'; Net = 'arterial_network_4_4'; Seed = 1; StopAfter = 100; ValEvery = 25; Cap = 170;
       Extra = @('--algo', 'iql', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') },
    @{ Name = 't24p_iqlnb05tauema_arterial_network_4_4_seed1'; Net = 'arterial_network_4_4'; Seed = 1; StopAfter = 100; ValEvery = 25; Cap = 170;
       Extra = @('--algo', 'iql', '--nb_reward', '0.5', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') },
    # 02:40: the IQL control gets WORSE after exploration ends (val 1.06 -> 1.65 by ep 99; lab IQL plateaus from
    # ep 20 for 1500 episodes). Unicorn uses gamma 0.95 (parameters.py), ARLGOS 0.99: a 25-30 min horizon at one
    # decision per 15-20 s, on networks that fill up over the hour. Probe gamma 0.95 next, alone and with nb_reward.
    @{ Name = 't24p_iqlg95tauema_arterial_network_4_4_seed1'; Net = 'arterial_network_4_4'; Seed = 1; StopAfter = 100; ValEvery = 25; Cap = 170;
       Extra = @('--algo', 'iql', '--gamma', '0.95', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') },
    @{ Name = 't24p_iqlnb05g95tauema_arterial_network_4_4_seed1'; Net = 'arterial_network_4_4'; Seed = 1; StopAfter = 100; ValEvery = 25; Cap = 170;
       Extra = @('--algo', 'iql', '--nb_reward', '0.5', '--gamma', '0.95', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') },
    @{ Name = 't24p_iqlg95tauema_grid_network_5_5_seed1'; Net = 'grid_network_5_5'; Seed = 1; StopAfter = 100; ValEvery = 25; Cap = 200;
       Extra = @('--algo', 'iql', '--gamma', '0.95', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') },
    # 05:20: nb_reward 0.5 + gamma 0.95 is the only variant still improving at ep 99 on Arterial (0.958, below the
    # lab IQL seed-1 best 1.035). Check it is not seed noise (seed 2), that it keeps improving (seed 1 to 200), and
    # whether it also helps the network IQL loses worst (Grid 5x5).
    @{ Name = 't24p_iqlnb05g95tauema_arterial_network_4_4_seed2'; Net = 'arterial_network_4_4'; Seed = 2; StopAfter = 100; ValEvery = 25; Cap = 170;
       Extra = @('--algo', 'iql', '--nb_reward', '0.5', '--gamma', '0.95', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') },
    @{ Name = 't24p_iqlnb05g95tauema_arterial_network_4_4_seed1'; Net = 'arterial_network_4_4'; Seed = 1; StopAfter = 200; ValEvery = 25; Cap = 170;
       Extend = $true; Marker = 'probe_done_200.json';
       Extra = @('--algo', 'iql', '--nb_reward', '0.5', '--gamma', '0.95', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') },
    @{ Name = 't24p_iqlnb05g95tauema_grid_network_5_5_seed1'; Net = 'grid_network_5_5'; Seed = 1; StopAfter = 100; ValEvery = 25; Cap = 200;
       Extra = @('--algo', 'iql', '--nb_reward', '0.5', '--gamma', '0.95', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') },
    @{ Name = 't24p_iqlnb10tauema_arterial_network_4_4_seed1'; Net = 'arterial_network_4_4'; Seed = 1; StopAfter = 100; ValEvery = 25; Cap = 170;
       Extra = @('--algo', 'iql', '--nb_reward', '1.0', '--target_tau', '0.0025', '--ema', '0.001', '--val_flow') }
    # 2026-12-13: the QMIX extensions below are dropped (IQL is the lead; long runs move to the lab PC):
    <#
    # ---- T24 round 3 (2026-12-11, overnight): EXTENSIONS. A probe is the prefix of a 1500-episode run, so
    # --resume continues it exactly (replay memory, RNG, optimiser and LR schedule are all restored). Do the
    # stabilised runs keep improving where the default collapsed (Grid 4x4 lab default: best at ep 99-299,
    # then gridlock)? Each chunk is its own <= 2 h process; Extend = never delete the run, Marker = per chunk.
    @{ Name = 't24p_tauema_grid_network_4_4_seed3'; Net = 'grid_network_4_4'; Seed = 3; StopAfter = 200; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_200.json';
       Extra = @('--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_graphmovetauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 1000; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_1000.json';
       Extra = @('--mixer', 'graph', '--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # the stabilisers on top of the recommended architecture (stopped at episode 2 on 12-09; restarts)
    @{ Name = 't24p_graphlntauema_grid_network_4_4_seed3'; Net = 'grid_network_4_4'; Seed = 3; StopAfter = 125; ValEvery = 25; Cap = 120;
       Extra = @('--mixer', 'graph', '--norm', 'layer', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_tauema_grid_network_4_4_seed3'; Net = 'grid_network_4_4'; Seed = 3; StopAfter = 300; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_300.json';
       Extra = @('--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    # paired control for the Cologne8 extension: the same model WITHOUT the stabilisers
    @{ Name = 't24p_graphmove_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 1000; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_1000.json';
       Extra = @('--mixer', 'graph', '--phase_head', 'movement') },
    @{ Name = 't24p_movetauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 1000; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_1000.json';
       Extra = @('--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_tauema_grid_network_4_4_seed3'; Net = 'grid_network_4_4'; Seed = 3; StopAfter = 400; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_400.json';
       Extra = @('--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_graphmovetauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 1500; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_1500.json';
       Extra = @('--mixer', 'graph', '--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_graphmove_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 1500; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_1500.json';
       Extra = @('--mixer', 'graph', '--phase_head', 'movement') },
    @{ Name = 't24p_movetauema_cologne_network_8_seed1'; Net = 'cologne_network_8'; Seed = 1; StopAfter = 1500; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_1500.json';
       Extra = @('--phase_head', 'movement', '--target_tau', '0.0025', '--ema', '0.001', '--val_online') },
    @{ Name = 't24p_tauema_grid_network_4_4_seed3'; Net = 'grid_network_4_4'; Seed = 3; StopAfter = 500; ValEvery = 50; Cap = 120;
       Extend = $true; Marker = 'probe_done_500.json';
       Extra = @('--target_tau', '0.0025', '--ema', '0.001', '--val_online') }
    #>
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
        $marker = Join-Path $runDir $(if ($p.Marker) { $p.Marker } else { "probe_done.json" })
        $tag = "$($p.Name) to $($p.StopAfter)"
        if (Test-Path $marker) { Say "skip ${tag}: finished"; continue }
        if ($p.Extend -and -not (Test-Path (Join-Path $runDir "model\latest.pt"))) {
            Say "skip ${tag}: nothing to extend (no latest.pt); the run is left untouched"; continue }
        $log = "logs\$($p.Name).log"
        $t0 = Get-Date
        $attempt = 0
        while ($true) {
            $a = @("-u", "driver_arlgos.py", "--net", $p.Net, "--seed", $p.Seed, "--episodes", 1500, "--name", $p.Name,
                   "--stop_after", $p.StopAfter, "--val_every", $p.ValEvery) + $p.Extra
            if (Test-Path (Join-Path $runDir "model\latest.pt")) { $a += "--resume" }
            elseif ($p.Extend) { Say "stop ${tag}: latest.pt vanished; the run is left untouched"; break }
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
