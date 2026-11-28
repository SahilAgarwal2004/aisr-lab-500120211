"""Exercise E4: Isolated KUKA physical scale sweep (0.70 to 1.00) without modifying baseline code."""
import argparse
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def resolve_sim_root(cli_root=None):
    """Locate the instructor AISR-Cross-Embodiment-PyBullet directory portably."""
    repo_root = os.path.dirname(EXP8_DIR)
    ws_root = os.path.dirname(repo_root)
    candidates = []
    if cli_root:
        candidates.append(cli_root)
    for env_var in ("AISR_XEMBODY_DIR", "XEMBODY_ROOT"):
        val = os.environ.get(env_var)
        if val:
            candidates.append(val)
    candidates.extend([
        os.path.join(ws_root, "_external", "AISR-Cross-Embodiment-PyBullet-work"),
        os.path.join(ws_root, "AISR-Cross-Embodiment-PyBullet-main"),
        os.path.join(ws_root, "AISR-Cross-Embodiment-PyBullet"),
        os.path.join(repo_root, "AISR-Cross-Embodiment-PyBullet"),
    ])
    for cand in candidates:
        p_dir = os.path.abspath(os.path.expanduser(cand))
        if os.path.isdir(os.path.join(p_dir, "xembody")):
            return p_dir
    raise SystemExit(
        "Could not locate the instructor AISR-Cross-Embodiment-PyBullet package (missing 'xembody/').\n"
        "Pass --sim-root <path>, set AISR_XEMBODY_DIR=<path>, or place AISR-Cross-Embodiment-PyBullet(-main) alongside this repository."
    )


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--sim-root",
        default=None,
        help="Path to AISR-Cross-Embodiment-PyBullet directory containing xembody/",
    )
    return ap


HERE = os.path.dirname(os.path.abspath(__file__))
EXP8_DIR = os.path.dirname(HERE)
RESULTS_DIR = os.path.join(EXP8_DIR, "results")
FIGS_DIR = os.path.join(EXP8_DIR, "figs")

_args = build_parser().parse_args()
SIM_ROOT = resolve_sim_root(_args.sim_root)
if SIM_ROOT not in sys.path:
    sys.path.insert(0, SIM_ROOT)

import pybullet as p
from xembody import World, expert_action
from xembody.robots import DOWN, EMBODIMENTS
from xembody.rollout import evaluate, summarise
from xembody.world import CUBE_HALF


def sample_workspace(robot, n, rng):
    pts = []
    for _ in range(n):
        q = rng.uniform(robot.lower, robot.upper)
        for k, j in enumerate(robot.movable):
            p.resetJointState(robot.uid, j, q[k], physicsClientId=robot.cid)
        pts.append(robot.tcp_position())
    robot.reset()
    return np.array(pts)


def ik_reachable(robot, target, tol=0.01):
    robot.reset()
    link_target = np.asarray(target) + robot.base_pos + [0, 0, robot.tcp_offset]
    for _ in range(8):
        q = p.calculateInverseKinematics(
            robot.uid, robot.ee_index, link_target.tolist(), DOWN,
            lowerLimits=robot.lower.tolist(), upperLimits=robot.upper.tolist(),
            jointRanges=robot.ranges.tolist(), restPoses=robot.rest.tolist(),
            maxNumIterations=200, residualThreshold=1e-5, physicsClientId=robot.cid,
        )
        q = np.clip(q, robot.lower, robot.upper)
        for k, j in enumerate(robot.movable):
            p.resetJointState(robot.uid, j, q[k], physicsClientId=robot.cid)
    err = np.linalg.norm(robot.tcp_position() - target)
    robot.reset()
    return err < tol


def task_grid():
    xs, ys = np.linspace(0.42, 0.60, 5), np.linspace(-0.25, 0.25, 9)
    zs = [2 * CUBE_HALF + 0.005, 0.15]
    return np.array([[x, y, z] for x in xs for y in ys for z in zs])


def main():
    scales = [0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00]
    grid = task_grid()
    seeds = [3000 + i for i in range(20)]  # exact Part 3 evaluation layouts
    policy = lambda obs, joints: expert_action(obs)

    rows = []
    for sc in scales:
        key = f"kuka_scale_{int(round(sc * 100))}"
        EMBODIMENTS[key] = dict(
            label=f"KUKA iiwa ({sc:.2f}x scale)",
            urdf="kuka_iiwa/model.urdf",
            ee_link="lbr_iiwa_link_7",
            tcp_offset=0.045,
            home=[0.0, 0.35, 0.0, -1.6, 0.0, 1.2, 0.0],
            scale=sc,
            fingers=[],
        )
        rng = np.random.default_rng(0)
        world = World(key)
        rb = world.stations[0].robot
        cloud = sample_workspace(rb, 3000, rng)
        ok = np.array([ik_reachable(rb, t) for t in grid])
        max_reach = float(np.linalg.norm(cloud[:, :2], axis=1).max())
        task_cov = float(ok.mean())
        world.close()

        summary = summarise(evaluate(key, policy, seeds, gui=False))
        row = {
            "scale": round(sc, 2),
            "robot_key": key,
            "max_reach_m": round(max_reach, 4),
            "task_coverage_pct": round(100.0 * task_cov, 1),
            "success_rate_pct": round(100.0 * float(summary["success_rate"]), 1),
            "mean_steps": round(float(summary["mean_steps"]), 2) if not np.isnan(summary["mean_steps"]) else float("nan"),
            "median_error_cm": round(float(summary["median_error_cm"]), 3),
        }
        rows.append(row)
        print(f"scale={sc:.2f} reach={max_reach:.3f}m cov={100*task_cov:5.1f}% succ={100*summary['success_rate']:5.1f}% err={summary['median_error_cm']:.3f}cm")

    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(FIGS_DIR, exist_ok=True)
    out_csv = os.path.join(RESULTS_DIR, "e4_scale_sweep.csv")
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["scale", "robot_key", "max_reach_m", "task_coverage_pct", "success_rate_pct", "mean_steps", "median_error_cm"],
        )
        w.writeheader()
        w.writerows(rows)

    scs = [r["scale"] for r in rows]
    reaches = [r["max_reach_m"] for r in rows]
    covs = [r["task_coverage_pct"] for r in rows]
    succs = [r["success_rate_pct"] for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3))
    ax1.plot(scs, reaches, "o-", color="#1f6fb5", lw=2, label="Max horizontal reach (m)")
    ax1.set_xlabel("KUKA scale factor")
    ax1.set_ylabel("Max horizontal reach (m)")
    ax1.set_title("Physical Scale vs. Horizontal Reach")
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc="upper left", fontsize=8.5)

    ax2.plot(scs, covs, "s--", color="#2ca02c", lw=2, label="Downward-tool task coverage (%)")
    ax2.plot(scs, succs, "o-", color="#e07b00", lw=2, label="Task-space expert success (%, 20 eps)")
    ax2.axhline(100.0, color="#666666", ls=":", lw=1.0, label="100% target criterion")
    ax2.set_xlabel("KUKA scale factor")
    ax2.set_ylabel("Percentage (%)")
    ax2.set_ylim(-5, 110)
    ax2.set_title("Physical Scale vs. Task Coverage & Pick-and-Place Success")
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc="lower right", fontsize=8.5)

    fig.suptitle("Exercise E4: Physical Scale and Capability Gap on KUKA iiwa (0.70x to 1.00x)")
    fig.tight_layout()
    out_png = os.path.join(FIGS_DIR, "fig8_7_e4_scale_sweep.png")
    fig.savefig(out_png, dpi=140)
    plt.close(fig)
    print(f"Saved {out_csv} and {out_png}")


if __name__ == "__main__":
    main()
