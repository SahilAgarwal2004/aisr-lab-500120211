# Experiment 7: Mobile Robot Simulation in Webots

- **Upstream Repository:** https://github.com/reshamrajs/webots-robotics-sim
- **Upstream Commit Hash:** `95c5db2fca5efbaf3923150c16110c0427e87542`
- **Prescribed Simulator (Preserved Untouched):** Webots `R2025a` (`2025-02-04`, `/Applications/Webots.app`)
- **Execution Simulator (Deviation Disclosed):** Webots `R2025a Nightly Build 26/11/2026` (commit `20bf9e65c87f6e98cea213964014a9fdaadfb058`, official Cyberbotics macOS DMG containing PR `#7032`)
- **Host Platform:** macOS 27.0 (`BuildVersion 26A428`, `Darwin 27.0.0`, `arm64`, Apple M2)

## macOS 27 Compatibility Investigation & Version Deviation

- The course manual prescribes Webots `R2025a`. On `macOS 27.0`, the frozen `R2025a` (`2025-02-04`) release fails to bind extern controller ports `1234–1244` (`Port 1234 is already in use`), even when `lsof -nP -iTCP:1234-1244` confirms all ports are free and when launched directly from native Terminal.app.
- **Root Cause (Upstream `#6976` / Fix `PR #7032`):** On macOS 27, a refused non-blocking `connect()` returns `EISCONN`, causing Qt's `waitForConnected()` inside `WbTcpServer::create()` to misclassify every free port as occupied. Cyberbotics fixed this in `PR #7032` (`55ed564`, merged 3 Oct 2026) via an explicit `getpeername()` check in `WbTcpServer.cpp`.
- **Additional macOS 27 Finding (`--minimize`):** Passing `--minimize` on macOS 27 triggers a Qt6 `QCocoaEventDispatcher` (`CFRunLoopSource0`) busy-spin at ~100% CPU. Omitting `--minimize` while keeping `--mode=fast --no-rendering --batch` lets each 120 s / 180 s simulation finish cleanly in ~7 s without altering physics or controller outputs.
- **Preservation & Approval Note:** The original `/Applications/Webots.app` (`R2025a`, `2025-02-04`) was left untouched. Simulations ran against the official `26 Nov 2026` prebuilt `R2025a Nightly Build` (`_external/Webots-R2025a-nightly.app`). Use of this nightly patch build instead of frozen `R2025a` is explicitly disclosed for professor approval.

## Selected Exercises (from `GUIDE.md` Section 10)
1. **Exercise 1 (Speed vs. safety):** Sweep `cruise` across `0.2, 0.4, 0.6, 0.8, 1.0` (3 repeats each, 120 s) to measure arena coverage vs. worst-robot stuck percentage.
2. **Exercise 6 (Escape the loop):** Extended `controllers/pioneer_lidar_nav/pioneer_lidar_nav.py` with wheel-odometry visited-cell memory (`--explore=0.8`; `explore=0.0` preserves baseline behaviour) so the Pioneer breaks out of its reactive closed loop and covers more of the 8 m × 8 m room.

## Commands Executed (33 Genuine Runs)
All 33 runs (Part A `default` & `cruise=0.9`, Part B `default`, `bubble=0.15`, `k_turn=0.5`, Exercise 1 sweep `0.2..1.0`, Exercise 6 `explore=0.8`; 3 repeats each) completed cleanly against `Webots R2025a Nightly Build 26/11/2026`, orchestrated and validated via the resumable manifest runner `run_all_exp7.sh` / `run_exp7_batch.py` (`run_manifest.json`, 33/33 verified; omitting `--minimize` in batch execution while upstream `tools/run_experiment.py` retains `--minimize`):
```bash
./_external/webots-robotics-sim/run_all_exp7.sh
python3 exp07-webots/analyze_exp7.py
```

## Summary of Measured Results (`results.json`)
- **Part A (120 s swarm, 3 repeats):**
  - `default`: mean path `6.50 m`, mean speed `0.054 m/s`, worst stuck `2.9%`, coverage `81.25%` (`81.2%` in Table 7.1, `SD = 0.0`).
  - `cruise=0.9`: mean path `10.64 m`, mean speed `0.089 m/s`, worst stuck `4.3%`, coverage `81.6%` (`SD = 0.0`).
- **Part B (180 s Pioneer 3-DX, 3 repeats, timestamps `0.00–179.84 s` at `0.32 s` logger step):**
  - `default`: path `81.95 m`, stuck `0.0%`, coverage `21.1%` (stable closed loop).
  - `bubble=0.15`: path `13.37 m`, stuck `79.1%`, coverage `12.1%` (safety bubble < 0.19 m chassis half-width; clips obstacle).
  - `k_turn=0.5`: path `74.34 m`, stuck `0.0%`, coverage `28.5%` (wider gentle turns shift loop geometry).
- **Exercise 1 (Cruise sweep `0.2..1.0`):** `0.2 -> 56.25% (56.2% in Table 7.3) / 0.3%`, `0.4 -> 77.0% / 1.6%`, `0.6 -> 82.4% / 28.1%`, `0.8 -> 85.2% / 3.5%` (best trade-off), `1.0 -> 86.3% / 16.6%`.
- **Exercise 6 (`explore=0.8`, 180 s):** path `62.17 m`, stuck `1.4%`, coverage `45.7%` (more than double the `21.1%` baseline coverage; see `figs/fig7_5_exercise6_explore.png`).
- **Note on `SD = 0.0` & Screenshot:** Under our fixed `--no-rendering --batch --mode=fast` setup on an unloaded Apple M2 host, the 3 repeats per setting produced identical trajectories (`SD = 0.0`); this observed agreement reflects that fixed configuration rather than a general guarantee of determinism across OS loads or GUI runs. `figs/fig7_1_webots_gui.png` is the genuine Webots application-window screenshot captured from `Webots R2025a Nightly Build 26/11/2026` running `swarm_arena.wbt` (showing scene tree, simulation toolbar, robots, obstacles, and controller console).
