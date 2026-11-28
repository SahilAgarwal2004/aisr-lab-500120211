"""Analyze genuine Webots R2025a CSV runs in runs/ and generate Experiment 7 figures + results.json."""
import csv
import glob
import json
import math
import os
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS_DIR = os.path.join(HERE, "runs")
FIGS_DIR = os.path.join(HERE, "figs")
os.makedirs(FIGS_DIR, exist_ok=True)

GRID = {"swarm": (0.8, 0.1), "pioneer": (4.0, 0.5)}


def compute_metrics(csv_path, world):
    half, cell = GRID[world]
    tracks = defaultdict(list)
    with open(csv_path) as f:
        for r in csv.DictReader(f):
            tracks[r["robot"]].append((float(r["t"]), float(r["x"]), float(r["y"])))
    visited = set()
    n = int(round(2 * half / cell))
    per_robot = {}
    for name, p in sorted(tracks.items()):
        length, stuck = 0.0, 0
        for (t0, x0, y0), (t1, x1, y1) in zip(p, p[1:]):
            d = math.hypot(x1 - x0, y1 - y0)
            length += d
            if d / max(t1 - t0, 1e-9) < 0.01:
                stuck += 1
        for _, x, y in p:
            ix = max(0, min(n - 1, int((x + half) / cell)))
            iy = max(0, min(n - 1, int((y + half) / cell)))
            visited.add((ix, iy))
        dur = max(p[-1][0] - p[0][0], 1e-9)
        per_robot[name] = {
            "path_m": length,
            "mean_speed_mps": length / dur,
            "stuck_pct": 100.0 * stuck / max(len(p) - 1, 1),
        }
    cov_pct = 100.0 * len(visited) / (n ** 2)
    paths = [v["path_m"] for v in per_robot.values()]
    speeds = [v["mean_speed_mps"] for v in per_robot.values()]
    stucks = [v["stuck_pct"] for v in per_robot.values()]
    return {
        "file": os.path.basename(csv_path),
        "per_robot": per_robot,
        "mean_path_m": float(np.mean(paths)),
        "mean_speed_mps": float(np.mean(speeds)),
        "mean_stuck_pct": float(np.mean(stucks)),
        "worst_stuck_pct": float(np.max(stucks)),
        "coverage_pct": float(cov_pct),
    }


def plot_trajectory_pair(csv_path, out_png, title_prefix):
    paths = defaultdict(list)
    with open(csv_path) as f:
        for row in csv.DictReader(f):
            paths[row["robot"]].append((float(row["x"]), float(row["y"])))
    allp = np.vstack([np.array(p) for p in paths.values()])
    H_ = 0.8 if np.abs(allp).max() < 0.85 else 4.0
    CELL = 0.1 if H_ < 1 else 0.5
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.6))
    for name, p in sorted(paths.items()):
        p = np.array(p)
        ax1.plot(p[:, 0], p[:, 1], lw=1.1, label=name)
        ax1.plot(*p[0], "o", ms=5, color=ax1.lines[-1].get_color())
    ax1.set(xlim=(-H_, H_), ylim=(-H_, H_), aspect="equal",
            xlabel="x (m)", ylabel="y (m)", title=f"{title_prefix}: Robot Paths (dot = start)")
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8, loc="best")

    bins = int(round(2 * H_ / CELL))
    H, _, _ = np.histogram2d(allp[:, 0], allp[:, 1], bins=bins, range=[[-H_, H_], [-H_, H_]])
    ax2.imshow(H.T > 0, origin="lower", extent=(-H_, H_, -H_, H_), cmap="Greens")
    ax2.set(xlabel="x (m)", ylabel="y (m)", aspect="equal",
            title=f"Coverage: {(H > 0).mean() * 100:.1f}% of {CELL * 100:.0f} cm grid")
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def main():
    csv_files = sorted(glob.glob(os.path.join(RUNS_DIR, "*.csv")))
    if not csv_files:
        raise SystemExit("No CSV run files found in runs/. Execute Webots runs first.")

    summary = {
        "webots_version": "R2025a Nightly Build 26/11/2026 (commit 20bf9e65c87f6e98cea213964014a9fdaadfb058)",
        "host_os": "macOS 27.0 (Build 26A428, Darwin 27.0.0, arm64, Apple M2)",
        "upstream_repo": "https://github.com/reshamrajs/webots-robotics-sim",
        "upstream_commit": "95c5db2fca5efbaf3923150c16110c0427e87542",
        "part_a": {},
        "part_b": {},
        "ex1": {},
        "ex6": {},
    }

    # Part A
    for setting, pattern in [("default", "swarm_default_r*.csv"), ("cruise=0.9", "swarm_cruise-0.9_r*.csv")]:
        runs = [compute_metrics(p, "swarm") for p in sorted(glob.glob(os.path.join(RUNS_DIR, pattern)))]
        if runs:
            summary["part_a"][setting] = {
                "runs": runs,
                "mean_path_m": float(np.mean([r["mean_path_m"] for r in runs])),
                "sd_path_m": float(np.std([r["mean_path_m"] for r in runs], ddof=1)) if len(runs) > 1 else 0.0,
                "mean_speed_mps": float(np.mean([r["mean_speed_mps"] for r in runs])),
                "sd_speed_mps": float(np.std([r["mean_speed_mps"] for r in runs], ddof=1)) if len(runs) > 1 else 0.0,
                "mean_stuck_pct": float(np.mean([r["mean_stuck_pct"] for r in runs])),
                "sd_stuck_pct": float(np.std([r["mean_stuck_pct"] for r in runs], ddof=1)) if len(runs) > 1 else 0.0,
                "worst_stuck_mean_pct": float(np.mean([r["worst_stuck_pct"] for r in runs])),
                "worst_stuck_sd_pct": float(np.std([r["worst_stuck_pct"] for r in runs], ddof=1)) if len(runs) > 1 else 0.0,
                "coverage_mean_pct": float(np.mean([r["coverage_pct"] for r in runs])),
                "coverage_sd_pct": float(np.std([r["coverage_pct"] for r in runs], ddof=1)) if len(runs) > 1 else 0.0,
            }

    # Generate Figure 7.2 from swarm default run 1
    swarm_r1 = os.path.join(RUNS_DIR, "swarm_default_r1.csv")
    if os.path.exists(swarm_r1):
        plot_trajectory_pair(swarm_r1, os.path.join(FIGS_DIR, "fig7_2_swarm_trajectories.png"), "e-puck Swarm (default)")

    # Part B
    for setting, pattern in [
        ("default", "pioneer_default_r*.csv"),
        ("bubble=0.15", "pioneer_bubble-0.15_r*.csv"),
        ("k_turn=0.5", "pioneer_k_turn-0.5_r*.csv"),
    ]:
        runs = [compute_metrics(p, "pioneer") for p in sorted(glob.glob(os.path.join(RUNS_DIR, pattern)))]
        if runs:
            summary["part_b"][setting] = {
                "runs": runs,
                "mean_path_m": float(np.mean([r["mean_path_m"] for r in runs])),
                "sd_path_m": float(np.std([r["mean_path_m"] for r in runs], ddof=1)) if len(runs) > 1 else 0.0,
                "mean_stuck_pct": float(np.mean([r["mean_stuck_pct"] for r in runs])),
                "sd_stuck_pct": float(np.std([r["mean_stuck_pct"] for r in runs], ddof=1)) if len(runs) > 1 else 0.0,
                "coverage_mean_pct": float(np.mean([r["coverage_pct"] for r in runs])),
                "coverage_sd_pct": float(np.std([r["coverage_pct"] for r in runs], ddof=1)) if len(runs) > 1 else 0.0,
            }

    pioneer_r1 = os.path.join(RUNS_DIR, "pioneer_default_r1.csv")
    if os.path.exists(pioneer_r1):
        plot_trajectory_pair(pioneer_r1, os.path.join(FIGS_DIR, "fig7_3_pioneer_trajectory.png"), "Pioneer 3-DX (default)")

    # Exercise 1
    cruises = ["0.2", "0.4", "0.6", "0.8", "1.0"]
    ex1_cov_mean, ex1_cov_sd, ex1_stuck_mean, ex1_stuck_sd, ex1_vals = [], [], [], [], []
    for c in cruises:
        runs = [compute_metrics(p, "swarm") for p in sorted(glob.glob(os.path.join(RUNS_DIR, f"ex1_cruise-{c}_r*.csv")))]
        if runs:
            ex1_vals.append(float(c))
            covs = [r["coverage_pct"] for r in runs]
            stucks = [r["worst_stuck_pct"] for r in runs]
            ex1_cov_mean.append(float(np.mean(covs)))
            ex1_cov_sd.append(float(np.std(covs, ddof=1)) if len(covs) > 1 else 0.0)
            ex1_stuck_mean.append(float(np.mean(stucks)))
            ex1_stuck_sd.append(float(np.std(stucks, ddof=1)) if len(stucks) > 1 else 0.0)
            summary["ex1"][c] = {
                "runs": runs,
                "coverage_mean_pct": ex1_cov_mean[-1],
                "coverage_sd_pct": ex1_cov_sd[-1],
                "worst_stuck_mean_pct": ex1_stuck_mean[-1],
                "worst_stuck_sd_pct": ex1_stuck_sd[-1],
            }

    if ex1_vals:
        fig, ax1 = plt.subplots(figsize=(7.5, 4.2))
        l1 = ax1.errorbar(ex1_vals, ex1_cov_mean, yerr=ex1_cov_sd, fmt="-o", color="tab:green", capsize=4, label="Mean coverage (%)")
        ax1.set_xlabel("Cruise speed parameter (fraction of max speed)")
        ax1.set_ylabel("Arena coverage (%)", color="tab:green")
        ax1.tick_params(axis="y", labelcolor="tab:green")
        ax1.set_ylim(0, 105)
        ax1.grid(True, alpha=0.3)

        ax2 = ax1.twinx()
        l2 = ax2.errorbar(ex1_vals, ex1_stuck_mean, yerr=ex1_stuck_sd, fmt="--s", color="tab:red", capsize=4, label="Worst-robot stuck (%)")
        ax2.set_ylabel("Worst-robot stuck time (%)", color="tab:red")
        ax2.tick_params(axis="y", labelcolor="tab:red")
        ax2.set_ylim(-5, 105)

        lines = [l1, l2]
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc="upper left")
        ax1.set_title("Exercise 1: e-puck Swarm Speed vs. Safety Trade-off (3 repeats each)")
        fig.tight_layout()
        fig.savefig(os.path.join(FIGS_DIR, "fig7_4_exercise1_tradeoff.png"), dpi=150)
        plt.close(fig)

    # Exercise 6
    ex6_runs = [compute_metrics(p, "pioneer") for p in sorted(glob.glob(os.path.join(RUNS_DIR, "ex6_explore-0.8_r*.csv")))]
    if ex6_runs:
        summary["ex6"]["explore=0.8"] = {
            "runs": ex6_runs,
            "mean_path_m": float(np.mean([r["mean_path_m"] for r in ex6_runs])),
            "sd_path_m": float(np.std([r["mean_path_m"] for r in ex6_runs], ddof=1)) if len(ex6_runs) > 1 else 0.0,
            "mean_stuck_pct": float(np.mean([r["mean_stuck_pct"] for r in ex6_runs])),
            "sd_stuck_pct": float(np.std([r["mean_stuck_pct"] for r in ex6_runs], ddof=1)) if len(ex6_runs) > 1 else 0.0,
            "coverage_mean_pct": float(np.mean([r["coverage_pct"] for r in ex6_runs])),
            "coverage_sd_pct": float(np.std([r["coverage_pct"] for r in ex6_runs], ddof=1)) if len(ex6_runs) > 1 else 0.0,
        }
        plot_trajectory_pair(os.path.join(RUNS_DIR, ex6_runs[0]["file"]),
                             os.path.join(FIGS_DIR, "fig7_5_exercise6_explore.png"),
                             "Ex. 6 (explore=0.8)")

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("Saved results.json and figures in", FIGS_DIR)


if __name__ == "__main__":
    main()

