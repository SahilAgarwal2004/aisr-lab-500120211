# Experiment 8 — Cross-Embodiment Transfer of a Manipulation Skill (PyBullet)

- **Status:** Executed & Verified (`28 Nov 2026`, local execution; scheduled session pending confirmation)
- **Source Package:** `AISR-Cross-Embodiment-PyBullet` (`README.md`, `MANUAL.md`, `docs/MANUAL.pdf`; source tree SHA-256 `ec00d3f5fa8a8c234f7f16a42791f921c86dafad63191943af8d8fcdd1259917`, untouched baseline)
- **Quarantine & Integrity:** Instructor reference outputs in `results/` were moved to `_external/AISR-Cross-Embodiment-PyBullet-reference-results/` prior to execution so every CSV and figure here comes strictly from local runs. Baseline `xembody/robots.py` (`kuka_mini` `scale=0.7`) and `experiments/` remain unmodified.

## Dedicated Environment (`aisr-xembody`)
Executed on **Apple M2 (`macOS 27.0`, `Darwin 27.0.0`, `arm64`)** inside a dedicated `conda-forge` environment created from `environment.yml` (separate from `.venv` used for Experiments 1–7):
- Python `3.11.18`
- PyBullet `3.25` (API `202010061`)
- NumPy `2.4.6`
- Matplotlib `3.11.2`
- scikit-learn `1.9.1`
- Pillow `13.0.0`

## Commands Executed
Inside `_external/AISR-Cross-Embodiment-PyBullet-work/` using `/opt/anaconda3/envs/aisr-xembody/bin/python`:
1. `python experiments/00_check_setup.py` (`SETUP OK`)
2. `python experiments/01_explore_embodiments.py --samples 3000` -> `results/01_embodiments.csv`, `figs/01_workspace.png`, `figs/01_robots.png`
3. `python experiments/02_joint_space_transfer.py --episodes 10` -> `results/02_joint_space_transfer.csv`, `figs/02_joint_space_paths.png`
4. `python experiments/03_task_space_transfer.py --episodes 20` -> `results/03_task_space_transfer.csv`, `figs/03_task_space_paths.png`
5. `python experiments/04_learn_once_deploy_many.py --source kuka_iiwa --demos 60 --episodes 20` -> `results/04_learn_once_deploy_many_kuka_iiwa.csv`, `figs/04_learn_once_deploy_many_kuka_iiwa.png`
6. `python experiments/05_multi_embodiment.py --demos 60 --episodes 20` -> `results/05_multi_embodiment.csv`, `figs/05_multi_embodiment.png`
7. `python experiments/06_side_by_side_demo.py --gif --policy results/models/bc_agnostic_kuka_iiwa.pkl --episodes 3` -> `06_side_by_side.gif`
8. **Exercise E1 (`xarm6` source):** `python experiments/04_learn_once_deploy_many.py --source xarm6 --demos 60 --episodes 20` and `python exercises/e1_xarm6_comparison.py` -> `results/04_learn_once_deploy_many_xarm6.csv`, `results/e1_source_comparison.csv`, `figs/fig8_6_e1_source_comparison.png`
9. **Exercise E4 (isolated KUKA scale sweep `0.70` to `1.00`):** `python exercises/e4_scale_sweep.py --sim-root /path/to/AISR-Cross-Embodiment-PyBullet` (or set `AISR_XEMBODY_DIR` / `XEMBODY_ROOT`, or place the clone under `_external/`) -> `results/e4_scale_sweep.csv`, `figs/fig8_7_e4_scale_sweep.png`

## Key Measured Results
- **Part 1 (`01_embodiments.csv`):** `kuka_iiwa` (`7` DOF, `0.945 m`, `100.0%`), `franka_panda` (`7` DOF, `0.944 m`, `100.0%`), `xarm6` (`6` DOF, `0.759 m`, `100.0%`), `kuka_mini` (`7` DOF, `0.662 m`, `47.8%`).
- **Part 2 (`02_joint_space_transfer.csv`):** `kuka_iiwa` `100%` (`1.42 cm`, `0.05 cm` error); `franka_panda`, `xarm6`, `kuka_mini` all `0%` (`29.2–34.3 cm`).
- **Part 3 (`03_task_space_transfer.csv`):** `kuka_iiwa`, `franka_panda`, `xarm6` all `100%` (`0.13–0.26 cm`); `kuka_mini` `30%` (`1.54 cm`).
- **Part 4 (`04_learn_once_deploy_many_kuka_iiwa.csv`):** `BC-agnostic` `100%/100%/100%/55%` vs `BC-proprio` `100%/0%/0%/0%`.
- **Part 5 (`05_multi_embodiment.csv`):** `BC-agnostic` `100%` unseen across all three robots (`0.11–0.46 cm`) vs `BC-proprio` `0%/5%/0%`.
- **Exercise E1 (`xarm6` source):** `BC-agnostic` transfers at `100%` (`kuka_iiwa`), `95%` (`franka_panda`), `100%` (`xarm6`), `55%` (`kuka_mini`); `BC-proprio` scores `0%` off-source.
- **Exercise E4 (`0.70–1.00` scale sweep):** Smallest tested scale reaching `100%` pick-and-place episode success is `0.85` (`0.803 m` reach, `94.4%` grid coverage); `0.95` reaches `100.0%` grid coverage (`0.897 m`).
