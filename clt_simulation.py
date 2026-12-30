"""
中央極限定理模擬：公平六面骰
執行方式：
    pip install -r requirements.txt
    python code/clt_simulation.py

此程式會在專案根目錄建立 data/ 與 figures/ 資料夾中的模擬資料及圖表。
"""
from pathlib import Path
import csv
import math
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures"
DATA_DIR.mkdir(exist_ok=True)
FIG_DIR.mkdir(exist_ok=True)

SEED = 20261230
REPETITIONS = 1000
SAMPLE_SIZES = [1, 5, 30]
rng = np.random.default_rng(SEED)

all_means = {}
summary = []

for n in SAMPLE_SIZES:
    # 每一列代表一組；每一欄代表該組的一次擲骰結果。
    rolls = rng.integers(1, 7, size=(REPETITIONS, n))
    means = rolls.mean(axis=1)
    all_means[n] = means

    # 匯出原始擲骰資料及各組樣本平均數。
    headers = ["group_id"] + [f"roll_{j}" for j in range(1, n + 1)] + ["sample_mean"]
    with (DATA_DIR / f"simulation_n{n}.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for i, (row, mean) in enumerate(zip(rolls, means), start=1):
            writer.writerow([i] + row.tolist() + [f"{mean:.6f}"])

    summary.append({
        "n": n,
        "mean": float(means.mean()),
        "sd": float(means.std(ddof=0)),
        "theoretical_sd": math.sqrt((35 / 12) / n),
        "min": float(means.min()),
        "max": float(means.max())
    })

# 匯出方便比較的長格式資料。
with (DATA_DIR / "sample_means_long.csv").open(
    "w", newline="", encoding="utf-8-sig"
) as f:
    writer = csv.writer(f)
    writer.writerow(["sample_size_n", "group_id", "sample_mean"])
    for n in SAMPLE_SIZES:
        for i, mean in enumerate(all_means[n], start=1):
            writer.writerow([n, i, f"{mean:.6f}"])

# 分別繪製三張直方圖。
for n in SAMPLE_SIZES:
    means = all_means[n]
    bins = np.arange(0.5, 7.5, 1) if n == 1 else np.linspace(1, 6, 26)
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.hist(means, bins=bins, edgecolor="black", alpha=0.78)
    ax.axvline(3.5, linestyle="--", linewidth=1.8, label="Theoretical mean = 3.5")
    ax.set_title(f"Sample means: n = {n} (1,000 groups)")
    ax.set_xlabel("Sample mean")
    ax.set_ylabel("Frequency (number of groups)")
    ax.set_xlim(0.5, 6.5)
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG_DIR / f"histogram_n{n}.png", dpi=180)
    plt.close(fig)

# 將三種樣本大小放在同一張圖比較。
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
for ax, n in zip(axes, SAMPLE_SIZES):
    means = all_means[n]
    bins = np.arange(0.5, 7.5, 1) if n == 1 else np.linspace(1, 6, 26)
    ax.hist(means, bins=bins, edgecolor="black", alpha=0.78)
    ax.axvline(3.5, linestyle="--", linewidth=1.6, label="Theoretical mean = 3.5")
    ax.set_title(f"Sample size n = {n}")
    ax.set_xlabel("Sample mean")
    ax.set_xlim(0.5, 6.5)
    ax.grid(axis="y", alpha=0.25)
axes[0].set_ylabel("組數（頻數）")
axes[0].legend()
fig.suptitle("Central Limit Theorem Simulation: Fair Die, 1,000 Groups per Setting", y=1.03)
fig.tight_layout()
fig.savefig(FIG_DIR / "clt_comparison.png", dpi=200, bbox_inches="tight")
plt.close(fig)

print("模擬完成。")
print("每種樣本大小均重複", REPETITIONS, "組；亂數種子 =", SEED)
print("理論母體平均數 = 3.5；母體變異數 = 35/12 =", round(35/12, 6))
print("n | 模擬平均數 | 模擬標準差 | 樣本平均數理論標準差 | 最小值 | 最大值")
for item in summary:
    print(
        f"{item['n']:>2} | {item['mean']:.4f} | {item['sd']:.4f} | "
        f"{item['theoretical_sd']:.4f} | {item['min']:.4f} | {item['max']:.4f}"
    )
print("資料位置：data/")
print("圖表位置：figures/")
