import os
import sys
import matplotlib.pyplot as plt
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "plots"))
from theme import apply_mpl_theme, COLORS, add_title_bar, int_axis
apply_mpl_theme()

_2008 = {}
_2025 = {}

for file in os.listdir("data/pitchers/"):
    df = pd.read_csv(os.path.join("data/pitchers/", file))
    df = df.drop_duplicates(subset=["year"])
    for index, row in df.iterrows():
        if row["year"] == 2008:
            _2008.update({row["career_year"]: _2008.get(row["career_year"], 0) + 1})
        elif row["year"] == 2025:
            _2025.update({row["career_year"]: _2025.get(row["career_year"], 0) + 1})

_2008_sum = sum(_2008.values())
_2025_sum = sum(_2025.values())

_2008_vals = [v / _2008_sum for v in _2008.values()]
_2025_vals = [v / _2025_sum for v in _2025.values()]


_2008_prop = {k: v / _2008_sum for k, v in _2008.items()}
_2025_prop = {k: v / _2025_sum for k, v in _2025.items()}

fig, ax = plt.subplots(figsize=(10, 6))
for year in sorted(set(_2008_prop) & set(_2025_prop)):
    p08, p25 = _2008_prop[year], _2025_prop[year]
    color = "#2ca02c" if p25 > p08 else "#d62728"
    ax.plot([year, year], [p08, p25], color=color, linewidth=2, alpha=0.7, zorder=1)

ax.scatter(list(_2008_prop.keys()), list(_2008_prop.values()), label="2008", alpha=0.9, color=COLORS["FF"], zorder=2)
ax.scatter(list(_2025_prop.keys()), list(_2025_prop.values()), label="2025", alpha=0.9, color=COLORS["CH"], zorder=2)
ax.set_xlabel("Career Year")
ax.set_ylabel("Proportion of Pitchers")
ax.grid()
int_axis(ax, "x")
ax.legend()
add_title_bar(fig, "Distribution of Pitcher Career Lengths: 2008 vs 2025")
plt.savefig("assets/plots/career_length_comparison.png")
