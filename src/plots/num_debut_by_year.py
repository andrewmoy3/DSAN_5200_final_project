import pandas as pd
import matplotlib.pyplot as plt
from theme import apply_mpl_theme, COLORS, add_title_bar
apply_mpl_theme()
# number of pitchers debuting in each year
df = pd.read_csv("data/full_pitchers.csv")
counts = df["debut_year"].value_counts().sort_index()

# remove years before 2008
counts = counts[counts.index >= 2008]
counts = counts[counts.index <= 2024]

years = [int(y) for y in counts.index]
values = counts.values

fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(years, values, color=COLORS["accent"])
ax.set_xlabel("Year")
ax.set_ylabel("Number of Debuting Pitchers")
ax.set_xticks(years)
ax.set_xticklabels([str(y) for y in years], rotation=45)
ax.grid()
add_title_bar(fig, "Number of Pitchers Debuting By Year")
plt.savefig("assets/plots/num_pitchers_debut_by_year.png")
plt.close()
