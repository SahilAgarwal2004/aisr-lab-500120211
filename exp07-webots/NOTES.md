# Experiment 7: Mobile Robot Simulation in Webots

- **Upstream Repository:** https://github.com/reshamrajs/webots-robotics-sim
- **Upstream Commit Hash:** `95c5db2fca5efbaf3923150c16110c0427e87542`
- **Simulator Installed:** Webots `R2025a` (`/Applications/Webots.app`)
- **Host Platform:** macOS 27.0 (Darwin 27.0.0, arm64, Apple M2)

## Selected Exercises (from `GUIDE.md` Section 10)
1. **Exercise 1 (Speed vs. safety):** Sweep `cruise` across `0.2, 0.4, 0.6, 0.8, 1.0` (3 repeats each, 120 s) to measure arena coverage vs. worst-robot stuck percentage.
2. **Exercise 6 (Escape the loop):** Extended `controllers/pioneer_lidar_nav/pioneer_lidar_nav.py` with wheel-odometry visited-cell memory (`--explore=0.8`; `explore=0.0` preserves baseline behaviour) so the Pioneer breaks out of its reactive closed loop and covers more of the 8 m × 8 m room.

## Commands Used
```bash
# Headless batch runs (run from external webots-robotics-sim clone in Terminal.app)
./run_all_exp7.sh
```
Individual commands inside `run_all_exp7.sh`:
```bash
python3 tools/run_experiment.py swarm --seconds 120 --name swarm_default_r1
python3 tools/run_experiment.py swarm --seconds 120 --set cruise=0.9 --name swarm_cruise-0.9_r1
python3 tools/run_experiment.py pioneer --seconds 180 --name pioneer_default_r1
python3 tools/run_experiment.py pioneer --seconds 180 --set bubble=0.15 --name pioneer_bubble-0.15_r1
python3 tools/run_experiment.py pioneer --seconds 180 --set k_turn=0.5 --name pioneer_k_turn-0.5_r1
python3 tools/run_experiment.py pioneer --seconds 180 --set explore=0.8 --name ex6_explore-0.8_r1
```

## Execution Status
Pending execution outside the sandboxed terminal (Webots `R2025a` requires TCP port binding `[1234–1244]` for extern-controller IPC and a GUI window screenshot of `worlds/swarm_arena.wbt` saved as `figs/fig7_1_webots_gui.png`).
