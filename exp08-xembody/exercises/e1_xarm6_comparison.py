"""Exercise E1: Compare KUKA iiwa source vs. xArm6 source cross-embodiment transfer."""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP8_DIR = os.path.dirname(HERE)
RESULTS_DIR = os.path.join(EXP8_DIR, "results")
FIGS_DIR = os.path.join(EXP8_DIR, "figs")


def load_rows(csv_path):
    with open(csv_path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    kuka_csv = os.path.join(RESULTS_DIR, "04_learn_once_deploy_many_kuka_iiwa.csv")
    xarm_csv = os.path.join(RESULTS_DIR, "04_learn_once_deploy_many_xarm6.csv")
    kuka_rows = load_rows(kuka_csv)
    xarm_rows = load_rows(xarm_csv)

    robots = ["kuka_iiwa", "franka_panda", "xarm6", "kuka_mini"]
    policies = ["expert", "BC-agnostic", "BC-proprio"]

    merged = []
    for src_name, rows in [("kuka_iiwa", kuka_rows), ("xarm6", xarm_rows)]:
        for r in rows:
            merged.append(
                {
                    "source": src_name,
                    "target_robot": r["robot"],
                    "policy": r["policy"],
                    "n": int(r["n"]),
                    "success_rate": float(r["success_rate"]),
                    "mean_steps": float(r["mean_steps"]) if r["mean_steps"] != "nan" else float("nan"),
                    "median_error_cm": float(r["median_error_cm"]),
                }
            )

    out_csv = os.path.join(RESULTS_DIR, "e1_source_comparison.csv")
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["source", "target_robot", "policy", "n", "success_rate", "mean_steps", "median_error_cm"],
        )
        w.writeheader()
        w.writerows(merged)

    # Grouped bar chart comparing KUKA source vs xArm6 source for BC-agnostic and BC-proprio
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5), sharey=True)
    x = np.arange(len(robots))
    width = 0.36
    for ax, pol in zip(axes, ["BC-agnostic", "BC-proprio"]):
        v_kuka = [
            next(m["success_rate"] for m in merged if m["source"] == "kuka_iiwa" and m["target_robot"] == rb and m["policy"] == pol)
            for rb in robots
        ]
        v_xarm = [
            next(m["success_rate"] for m in merged if m["source"] == "xarm6" and m["target_robot"] == rb and m["policy"] == pol)
            for rb in robots
        ]
        b1 = ax.bar(x - width / 2, v_kuka, width, label="Source: kuka_iiwa (7-DOF)", color="#e07b00")
        b2 = ax.bar(x + width / 2, v_xarm, width, label="Source: xarm6 (6-DOF)", color="#1f6fb5")
        ax.bar_label(b1, labels=[f"{v:.0%}" for v in v_kuka], fontsize=8, padding=2)
        ax.bar_label(b2, labels=[f"{v:.0%}" for v in v_xarm], fontsize=8, padding=2)
        ax.set_xticks(x, robots)
        ax.set_ylim(0, 1.26)
        ax.set_title(f"Exercise E1: {pol} Deployment")
        ax.grid(axis="y", alpha=0.3)
        ax.legend(fontsize=8, loc="upper center", ncol=2)
    axes[0].set_ylabel("Pick-and-place success rate")
    fig.suptitle("Exercise E1: Effect of Source Embodiment (kuka_iiwa vs. xarm6, 60 demos, 20 eval episodes)")
    fig.tight_layout()
    out_png = os.path.join(FIGS_DIR, "fig8_6_e1_source_comparison.png")
    fig.savefig(out_png, dpi=140)
    plt.close(fig)
    print(f"Saved {out_csv} and {out_png}")


if __name__ == "__main__":
    main()
