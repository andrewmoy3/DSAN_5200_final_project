import pandas as pd
import matplotlib.pyplot as plt
from theme import apply_mpl_theme, COLORS, add_title_bar
apply_mpl_theme()
# number of pitchers in each year
counts = {}
df = pd.read_csv("data/full_pitchers.csv")
for year in range(2008, 2025):
    df[str(year)] = df.apply(lambda row: 1 if row['debut_year'] <= year <= row['retire_year'] else 0, axis=1)
    counts[year] = df[str(year)].sum()

years = list(counts.keys())
values = list(counts.values())

fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(years, values, color=COLORS["accent"])
ax.set_xlabel("Year")
ax.set_ylabel("Number of Active Pitchers")
ax.set_xticks(years)
ax.set_xticklabels([str(y) for y in years], rotation=45)
ax.grid()
add_title_bar(fig, "Number of Active MLB Pitchers Over Time")
plt.savefig("assets/plots/num_pitchers_by_year.png")
plt.close()
