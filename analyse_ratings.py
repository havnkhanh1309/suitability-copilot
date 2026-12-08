"""Reproduces the main hypothesis tests of thesis Chapter 4 from results/expert_ratings_raw.csv.

Score of a script = mean of T1-T5; block = persona; each persona's score is the mean of the three raters.
Friedman test across A, B, C; Wilcoxon signed-rank tests (C > A and C > B one-sided, B vs A two-sided) with Holm correction.
Usage:  python analyse_ratings.py
"""
from pathlib import Path

import pandas as pd
from scipy.stats import friedmanchisquare, wilcoxon

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "results" / "expert_ratings_raw.csv")
d["score"] = d[["T1", "T2", "T3", "T4", "T5"]].mean(axis=1)

print("Mean score by configuration (108 ratings):")
print(d.groupby("config")["score"].agg(["mean", "std"]).round(2), "\n")

block = d.groupby(["persona", "config"])["score"].mean().unstack()
chi2, p = friedmanchisquare(block["A"], block["B"], block["C"])
n, k = block.shape
print(f"Friedman: chi2(2) = {chi2:.2f}, p = {p:.4f}, Kendall's W = {chi2 / (n * (k - 1)):.2f}")

tests = [("C > A", block["C"], block["A"], "greater"), ("C > B", block["C"], block["B"], "greater"),
         ("B vs A", block["B"], block["A"], "two-sided")]
raw = [(name, wilcoxon(x, y, alternative=alt).pvalue) for name, x, y, alt in tests]
order = sorted(range(len(raw)), key=lambda i: raw[i][1])
holm, running = {}, 0.0
for rank, i in enumerate(order):
    running = max(running, min(1.0, (len(raw) - rank) * raw[i][1]))
    holm[raw[i][0]] = running
for name, praw in raw:
    print(f"Wilcoxon {name}: p = {praw:.4f}, Holm-adjusted p = {holm[name]:.3f}")

print("\nErrors flagged by configuration:", d.groupby("config")[[f"L{i}" for i in range(1, 8)]].sum().sum(axis=1).to_dict())
print("Share of ratings judging the handling decision suitable:", d.groupby("config")["suitable_handling"].mean().round(2).to_dict())
