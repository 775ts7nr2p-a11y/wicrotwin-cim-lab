"""Render the README chart from summary.csv. Requires Matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

BASE = Path(__file__).resolve().parent / "results"
with (BASE/"summary.csv").open(encoding="utf8") as f:
    data = {(r["policy"], int(r["bits"])):r for r in csv.DictReader(f)
            if r["rows"] == "256" and float(r["sigma_pct"]) == 2.0}

ink = "#112B43"
muted = "#506679"
green = "#007568"
paper = "#F9FAF7"
plt.rcParams.update({"font.family":"DejaVu Sans", "text.color":ink})
fig = plt.figure(figsize=(12, 6.6), dpi=150, facecolor=paper)
def text(x, y, s, size, color=ink, bold=False, **kwargs):
    fig.text(x, y, s, fontsize=size, color=color,
             weight="bold" if bold else "normal", va="center", **kwargs)
def rule(y):
    fig.add_artist(Line2D([.05,.95],[y,y],transform=fig.transFigure,lw=.8,color="#C9D5D8"))
text(.05,.93,"MicroTwin",16,ink,True)
text(.95,.93,"CIM LAB    /    EXPERIMENT 01",10,green,True,ha="right")
rule(.878)
text(.05,.80,"More ADC bits or a wider range?",27,ink,True)
text(.05,.73,"256-row tiles   /   2% programming noise per device   /   5 paired seeds",13,muted)
text(.05,.63,"ADC SETTING",9,muted,True)
text(.345,.63,"RELATIVE OUTPUT ERROR     ↓",9,muted,True)
text(.95,.63,"CLIPPED",9,muted,True,ha="right")
for y, (policy, bits) in zip([.55,.445,.34,.235],
                              [("reuse64",6),("reuse64",8),("retune",6),("retune",8)]):
    row = data[policy,bits]
    err = float(row["error_pct"])
    clipped = float(row["clipped_pct"])
    color = ink if policy=="reuse64" else green
    label = "64-row range" if policy=="reuse64" else "256-row range"
    text(.05,y,f"{bits} bit",13,color,True)
    text(.124,y,label,12,color)
    fig.add_artist(Rectangle((.345,y-.021),.404,.042, transform=fig.transFigure,
                             color="#E5EBEB",lw=0))
    fig.add_artist(Rectangle((.345,y-.021),.404*err/20,.042, transform=fig.transFigure,
                             color=color,lw=0))
    text(.833,y,f"{err:.2f}%",13,color,True,ha="right")
    text(.95,y,f"{clipped:.2f}%",13,color,False,ha="right")
rule(.148)
text(.05,.094,"Synthetic differential array   •   256 × 64 weights   •   ADC range set by the 99.9th percentile",10.5,muted)
text(.05,.048,"Bars show mean relative Frobenius error on a 0–20% scale. Clipped is the share of partial sums outside the ADC range.",9.5,muted)
fig.savefig(BASE/"range-vs-bits.png",dpi=150)
