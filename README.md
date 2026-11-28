# AISR Laboratory Repository — Sahil Agarwal (`500120211`)

- **Student Name:** Sahil Agarwal
- **SAP ID:** `500120211`
- **University Roll No.:** `R2142230855`
- **Batch / Cohort:** `D` (`B.Tech CSE AI & ML B4`)
- **Laboratory Partner(s):** None — Individual Work
- **University:** University of Petroleum and Energy Studies (UPES), Dehradun
- **School / Programme:** School of Computer Science — B.Tech CSE (AI & ML), Semester VII (Autumn 2026–27)
- **Course:** `CSAI4014` — Algorithms for Intelligent Systems and Robotics
- **Course Teacher:** Dr. Resham Raj Shivwanshi
- **GitHub Repository:** https://github.com/SahilAgarwal2004/aisr-lab-500120211

---

## Experiment Index & Completion Status

| Exp. | Title | Scheduled Session (Batch D) | Status | Key Artifact |
|---|---|---|---|---|
| 1 | Time and Frequency Domain, and the Pendulum | Session 1 (25 Aug 2026) | Executed & Verified | [`exp01-signals/exp01.ipynb`](exp01-signals/exp01.ipynb) |
| 2 | The Eight Queens Problem | Session 2 (01 Sep 2026) | Executed & Verified | [`exp02-queens/exp02.ipynb`](exp02-queens/exp02.ipynb) |
| 3 | Breadth-First and Depth-First Search | Session 3 (08 Sep 2026) | Executed & Verified | [`exp03-search/exp03.ipynb`](exp03-search/exp03.ipynb) |
| 4 | Hill Climbing | Session 3 (08 Sep 2026) | Executed & Verified | [`exp04-hillclimb/exp04.ipynb`](exp04-hillclimb/exp04.ipynb) |
| 5 | Reinforcement Learning (Tabular Q-Learning) | Session 4 (15 Sep 2026) | Executed & Verified | [`exp05-rl/exp05.ipynb`](exp05-rl/exp05.ipynb) |
| 6 | A Simple Neural Network | Session 5 (22 Sep 2026) | Executed & Verified | [`exp06-neural/exp06.ipynb`](exp06-neural/exp06.ipynb) |
| 7 | Mobile Robot Simulation in Webots: Reactive Swarm and Lidar Navigation | Pending confirmation | Executed & Verified (`R2025a Nightly Build 26/11/2026` — see `NOTES.md`) | [`exp07-webots/NOTES.md`](exp07-webots/NOTES.md) |
| 8 | Cross-Embodiment Transfer of a Manipulation Skill (PyBullet) | Pending confirmation | Executed & Verified (`aisr-xembody`, Python 3.11 + PyBullet 3.25) | [`exp08-xembody/NOTES.md`](exp08-xembody/NOTES.md) |

> **Note:** Batch D dates above reflect the course schedule in `Laboratory_Manual_Exp1-6.pdf` (§1.1), not verified historical execution dates.

---

## Repository Structure

```text
aisr-lab-500120211/
├── README.md
├── requirements.txt
├── .gitignore
├── exp01-signals/
│   ├── exp01.ipynb
│   ├── results.json
│   └── figs/
├── exp02-queens/
│   ├── exp02.ipynb
│   ├── results.json
│   └── figs/
├── exp03-search/
│   ├── exp03.ipynb
│   ├── results.json
│   └── figs/
├── exp04-hillclimb/
│   ├── exp04.ipynb
│   ├── results.json
│   └── figs/
├── exp05-rl/
│   ├── exp05.ipynb
│   ├── results.json
│   └── figs/
├── exp06-neural/
│   ├── exp06.ipynb
│   ├── results.json
│   └── figs/
├── exp07-webots/
│   ├── controllers/pioneer_lidar_nav/pioneer_lidar_nav.py
│   ├── runs/
│   ├── figs/
│   ├── analyze_exp7.py
│   └── NOTES.md
└── exp08-xembody/
    ├── results/       (CSVs for Parts 1–5 + Exercises E1 & E4)
    ├── figs/          (Figures 8.1–8.7 + setup snapshot & robot view)
    ├── exercises/     (e1_xarm6_comparison.py, e4_scale_sweep.py)
    └── NOTES.md
```

---

## Environment & Installation

Tested on **macOS 27.0 (`Darwin 27.0.0`, `arm64`, Apple M2)** with **Python 3.12.7**:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Key tested dependency versions (pinned in [`requirements.txt`](requirements.txt)):
- `numpy==2.5.5`
- `scipy==1.18.1`
- `matplotlib==3.11.2`
- `jupyterlab==4.6.6`
- `nbclient==0.11.0`, `nbconvert==7.17.2`, `ipykernel==7.4.0`

---

## Running Notebooks (Experiments 1–6)

Execute any notebook from top to bottom on a fresh kernel from inside its directory so relative figure paths resolve cleanly:

```bash
cd exp01-signals && jupyter nbconvert --to notebook --execute --inplace exp01.ipynb
```

Repeat similarly for `exp02-queens/exp02.ipynb` through `exp06-neural/exp06.ipynb`.

---

## Experiment 7 (Webots R2025a Nightly Build 26/11/2026) Notes & Instructions

- **macOS 27 Compatibility Deviation:** Frozen Webots `R2025a` (`2025-02-04`) fails on macOS 27.0 (`Port 1234 is already in use`, Cyberbotics issue `#6976`). Simulations were executed on the official Cyberbotics `R2025a Nightly Build 26/11/2026` (`20bf9e65c87f`, containing `PR #7032`), subject to professor approval, while preserving frozen `/Applications/Webots.app`. Passing `--minimize` also hangs Qt6 `QCocoaEventDispatcher` on macOS 27, so `run_exp7_batch.py` omits `--minimize` (whereas upstream `tools/run_experiment.py` retains `--minimize`). See [`exp07-webots/NOTES.md`](exp07-webots/NOTES.md).

1. Clone the official course repository:
   ```bash
   git clone https://github.com/reshamrajs/webots-robotics-sim.git
   ```
   (Verified upstream commit: `95c5db2fca5efbaf3923150c16110c0427e87542`.)
2. Copy the extended controller from `exp07-webots/controllers/pioneer_lidar_nav/pioneer_lidar_nav.py` into `webots-robotics-sim/controllers/pioneer_lidar_nav/` (default `explore=0.0` preserves baseline behaviour; `explore=0.8` enables Exercise 6 visited-cell exploration).
3. Run the 33 batch simulations (3 repeats per setting, 120 s for swarm, 180 s for Pioneer), copy the generated CSVs into `exp07-webots/runs/`, and run:
   ```bash
   python3 exp07-webots/analyze_exp7.py
   ```
4. `exp07-webots/figs/fig7_1_webots_gui.png` holds a genuine application-window screenshot of `worlds/swarm_arena.wbt` running in `Webots R2025a Nightly Build 26/11/2026` (scene tree, simulation toolbar, robots, obstacles, and controller console).

---

## Experiment 8 (PyBullet Cross-Embodiment Transfer) Environment & Commands

Experiment 8 runs in a **separate** Python 3.11 environment (`aisr-xembody`) so the Python 3.12 `.venv` for Experiments 1–7 remains untouched:

- **Tested Versions (`osx-arm64`, Apple M2, `conda-forge`):** `Python 3.11.18`, `pybullet==3.25` (API `202010061`), `numpy==2.4.6`, `matplotlib==3.11.2`, `scikit-learn==1.9.1`, `pillow==13.0.0`.
- **Setup (Route A — recommended conda-forge):**
  ```bash
  conda env create -f environment.yml -y
  conda activate aisr-xembody
  ```
  *(If building from source with `pip` on macOS Command Line Tools 16+ hits the PyBullet `zlib/zutil.c` `fdopen` error, install with `CFLAGS="-Dfdopen=fdopen" pip install -r requirements.txt`.)*
- **Reproduce Baseline (Parts 0–5) & Exercises (E1, E4):**
  ```bash
  python experiments/00_check_setup.py
  python experiments/01_explore_embodiments.py --samples 3000
  python experiments/02_joint_space_transfer.py --episodes 10
  python experiments/03_task_space_transfer.py --episodes 20
  python experiments/04_learn_once_deploy_many.py --source kuka_iiwa --demos 60 --episodes 20
  python experiments/05_multi_embodiment.py --demos 60 --episodes 20
  python experiments/04_learn_once_deploy_many.py --source xarm6 --demos 60 --episodes 20   # Exercise E1
  python exp08-xembody/exercises/e1_xarm6_comparison.py
  python exp08-xembody/exercises/e4_scale_sweep.py                                         # Exercise E4
  ```
- Locally generated baseline + exercise CSVs, figures, and exercise scripts are stored in [`exp08-xembody/`](exp08-xembody/NOTES.md); unmodified simulator modules are omitted per repository policy.

---

## Sources & AI Assistance Disclosure

- **Professor-provided course materials:** `Laboratory_Manual_Exp1-6.pdf`, `AISR_Lab_Report_Guidelines.pdf`, `AISR_Sample_Lab_Report.docx`, `https://github.com/reshamrajs/webots-robotics-sim`, and `AISR-Cross-Embodiment-PyBullet` (`README.md`, `MANUAL.md`, `docs/MANUAL.pdf`) (Dr. Resham Raj Shivwanshi, UPES Dehradun).
- **Reference textbooks & software documentation:** Oppenheim & Schafer (*Discrete-Time Signal Processing*), Åström & Murray (*Feedback Systems*), Russell & Norvig (*Artificial Intelligence: A Modern Approach*), Sutton & Barto (*Reinforcement Learning: An Introduction*), Michel (*Webots*), Open X-Embodiment, Doshi et al. (*CrossFormer*), Laskey et al. (*DART*), Coumans & Bai (*PyBullet*), and official NumPy/SciPy/Matplotlib/scikit-learn documentation.
- **AI assistants:** ChatGPT (used by the student to structure the assignment execution prompt) and Antigravity (used to scaffold notebooks, execute verification checks, execute Experiment 7 Webots and Experiment 8 PyBullet runs, author Exercise E1/E4/6 scripts, and draft report text/formatting). All generated code and outputs remain subject to personal review and viva verification by Sahil Agarwal.

