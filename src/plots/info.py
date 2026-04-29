import os
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np
import pandas as pd
from theme import apply_mpl_theme, COLORS, NAVY, FG, BG, GRID, add_title_bar
apply_mpl_theme()

START_YEAR = 2008
END_YEAR = 2025
PITCH_TYPES = ["FF", "SL", "CH", "CU"]
PITCH_LABELS = {"FF": "Fastball", "SL": "Slider", "CH": "Changeup", "CU": "Curveball"}

all_rows = []
for file in os.listdir("data/pitchers/"):
    df = pd.read_csv(os.path.join("data/pitchers/", file))
    df = df[df["count"] >= 50]
    if df.empty:
        continue
    df["pitcher"] = file.replace(".csv", "")
    all_rows.append(df[["pitcher", "pitch_type", "year", "count", "avg_release_speed"]])

raw = pd.concat(all_rows, ignore_index=True)
pitch_velo = {}


def weighted(g):
    return np.average(g["avg_release_speed"], weights=g["count"])


for pitch in PITCH_TYPES:
    pitch_df = raw[raw["pitch_type"] == pitch]
    df_2008 = weighted(pitch_df[pitch_df["year"] == START_YEAR])
    df_2025 = weighted(pitch_df[pitch_df["year"] == END_YEAR])
    pitch_velo[pitch] = {"start": df_2008, "end": df_2025, "delta": df_2025 - df_2008}

ff = raw[raw["pitch_type"] == "FF"]

yearly = ff.groupby("year").apply(lambda g: pd.Series({
    "n_pitchers": g["pitcher"].nunique(),
    "avg_velo": weighted(g),
    "pitches_95plus": int(g.loc[g["avg_release_speed"] >= 95, "count"].sum()),
    "pitchers_95plus": g.loc[g["avg_release_speed"] >= 95, "pitcher"].nunique(),
    "pitchers_100plus": g.loc[g["avg_release_speed"] >= 100, "pitcher"].nunique(),
    "max_velo": g["avg_release_speed"].max(),
}), include_groups=False).reset_index().sort_values("year")

s = yearly[yearly["year"] == START_YEAR].iloc[0]
e = yearly[yearly["year"] == END_YEAR].iloc[0]

pitcher_pct = (e["n_pitchers"] - s["n_pitchers"]) / s["n_pitchers"] * 100
velo_total = pitch_velo["FF"]["delta"]
velo_pct = velo_total / pitch_velo["FF"]["start"] * 100
yoy_avg = yearly["avg_velo"].diff().dropna().mean()
p95_end = int(e["pitches_95plus"])
p95_start = int(s["pitches_95plus"])
p95_pct = (p95_end - p95_start) / p95_start * 100
share_95_start = s["pitchers_95plus"] / s["n_pitchers"] * 100
share_95_end = e["pitchers_95plus"] / e["n_pitchers"] * 100
p100_start = int(s["pitchers_100plus"])
p100_end = int(e["pitchers_100plus"])
max_velo_start = float(s["max_velo"])
max_velo_end = float(e["max_velo"])
most_improved = max(pitch_velo, key=lambda k: pitch_velo[k]["delta"])
most_improved_delta = pitch_velo[most_improved]["delta"]


############
# layout
############
fig = plt.figure(figsize=(13, 6.5))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 13)
ax.set_ylim(0, 6.5)
ax.axis("off")
ax.add_patch(Rectangle((0, 0), 13, 6.5, facecolor=BG, zorder=0))


def card(x, y, w, h, fc="white", z=1):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.18",
        linewidth=0, facecolor=fc, edgecolor=fc, zorder=z,
    )
    ax.add_patch(p)


def accent_bar(x, y, w, color, z=3, h=0.07):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, linewidth=0, zorder=z))


def label_row(x_left, x_right, y, num, num_color, title, title_color):
    ax.text(x_left, y, num, ha="left", va="center", color=num_color,
            fontsize=11, fontweight="bold", zorder=4, family="monospace")
    ax.text(x_right, y, title, ha="right", va="center", color=title_color,
            fontsize=9, fontweight="bold", zorder=4)


add_title_bar(fig, "The Velocity Era: MLB Pitch Speeds, 2008 vs. 2025")

# ============= ROW 1 =============
# A: Hero — FF velocity (top-left, navy)
AX, AY, AW, AH = 0.5, 2.95, 4.5, 2.75
card(AX, AY, AW, AH, fc=NAVY)
accent_bar(AX + 0.35, AY + AH - 0.4, AW - 0.7, COLORS["CH"])
label_row(AX + 0.35, AX + AW - 0.35, AY + AH - 0.7,
          "01", COLORS["CH"], "FASTBALL VELOCITY", "white")
ax.text(AX + AW / 2, AY + AH - 1.55, f"+{velo_total:.1f}",
        ha="center", va="center", color="white", fontsize=72,
        fontweight="bold", zorder=4)
ax.text(AX + AW / 2, AY + AH - 2.15, "MPH",
        ha="center", va="center", color=COLORS["CH"], fontsize=16,
        fontweight="bold", zorder=4)
ax.text(AX + AW / 2, AY + 0.3,
        f"+{velo_pct:.1f}% jump in average fastball speed",
        ha="center", va="center", color="white", fontsize=10,
        style="italic", zorder=4)

# B: Velocity by pitch type bar chart (top-right, white)
BX, BY, BW, BH = 5.2, 2.95, 7.3, 2.75
card(BX, BY, BW, BH, fc="white")
accent_bar(BX + 0.35, BY + BH - 0.4, BW - 0.7, COLORS["FF"])
label_row(BX + 0.35, BX + BW - 0.35, BY + BH - 0.7,
          "02", COLORS["FF"], "VELOCITY BY PITCH TYPE", NAVY)

chart_x0 = BX + 0.6
chart_y0 = BY + 0.55
chart_w = BW - 1.2
chart_h = BH - 1.3

deltas = [pitch_velo[pt]["delta"] for pt in PITCH_TYPES]
max_delta = max(deltas) * 1.25

# Baseline rule at y=0
ax.add_patch(Rectangle((chart_x0, chart_y0), chart_w, 0.015,
                       facecolor=GRID, linewidth=0, zorder=4))

slot_w = chart_w / len(PITCH_TYPES)
bar_w = slot_w * 0.45
for i, pt in enumerate(PITCH_TYPES):
    delta = pitch_velo[pt]["delta"]
    cx = chart_x0 + i * slot_w + slot_w / 2
    bar_h = (delta / max_delta) * chart_h
    ax.add_patch(Rectangle((cx - bar_w / 2, chart_y0), bar_w, bar_h,
                           facecolor=COLORS[pt], linewidth=0, zorder=4))
    # Big delta label inside / above the bar
    ax.text(cx, chart_y0 + bar_h + 0.12, f"+{delta:.1f}",
            ha="center", va="bottom", color=NAVY, fontsize=14,
            fontweight="bold", zorder=5)
    # 2008 → 2025 detail
    ax.text(cx, chart_y0 - 0.18, PITCH_LABELS[pt],
            ha="center", va="top", color=NAVY, fontsize=10,
            fontweight="bold", zorder=5)
    ax.text(cx, chart_y0 - 0.4,
            f"{pitch_velo[pt]['start']:.1f} → {pitch_velo[pt]['end']:.1f} mph",
            ha="center", va="top", color=FG, fontsize=8, zorder=5)

# ============= ROW 2 — four small cards =============
R2_Y, R2_H = 1.05, 1.7
GAP = 0.2
SMALL_W = (12 - 3 * GAP) / 4

def small_card(idx, x, fc, num_color, title, title_color, big, big_color,
               sub, sub_color, accent_color, accent_full=False):
    card(x, R2_Y, SMALL_W, R2_H, fc=fc)
    if accent_full:
        accent_bar(x, R2_Y + R2_H - 0.08, SMALL_W, accent_color)
    else:
        accent_bar(x + 0.3, R2_Y + R2_H - 0.3, 1.0, accent_color)
    label_row(x + 0.3, x + SMALL_W - 0.3, R2_Y + R2_H - 0.5,
              idx, num_color, title, title_color)
    ax.text(x + 0.3, R2_Y + 0.7, big,
            ha="left", va="center", color=big_color,
            fontsize=32, fontweight="bold", zorder=4)
    ax.text(x + 0.3, R2_Y + 0.25, sub,
            ha="left", va="center", color=sub_color,
            fontsize=8.5, style="italic", zorder=4)


X1 = 0.5
X2 = X1 + SMALL_W + GAP
X3 = X2 + SMALL_W + GAP
X4 = X3 + SMALL_W + GAP

small_card("03", X1, "white", COLORS["FF"], "TOTAL PITCHERS USED", NAVY,
           f"+{pitcher_pct:.0f}%", NAVY,
           f"{int(s['n_pitchers'])} (2008) → {int(e['n_pitchers'])} (2025)", FG,
           COLORS["FF"], accent_full=True)

small_card("04", X2, COLORS["CH"], NAVY, "VELO INCREASE", NAVY,
           f"+{yoy_avg:.2f}", "white",
           f"average mph gain from {START_YEAR} to {END_YEAR}", "white",
           NAVY, accent_full=False)

small_card("05", X3, "white", COLORS["SL"], "PITCHERS AVG 95+", NAVY,
           f"{share_95_end:.0f}%", NAVY,
           f"of MLB pitchers, vs {share_95_start:.0f}% in {START_YEAR}", FG,
           COLORS["SL"], accent_full=True)

small_card("06", X4, NAVY, COLORS["CH"], "FASTBALLS 95+", "white",
           f"{p95_end/1000:.0f}K", "white",
           f"thrown in {END_YEAR} (+{p95_pct:.0f}%)", "white",
           COLORS["CH"], accent_full=False)

plt.savefig("assets/plots/info_velocity_era.png", bbox_inches="tight", facecolor=BG)
plt.close()
