import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from theme import apply_mpl_theme, COLORS, add_title_bar
apply_mpl_theme()

full_df = []

for file in os.listdir("data/pitchers/"):
    df = pd.read_csv(os.path.join("data/pitchers/", file))
    df = df[df["pitch_type"] == "FF"]
    df = df[df["count"] >= 50]
    if len(df) < 2:
        continue
    df = df.sort_values("age")
    df["prev_velo"] = df["avg_release_speed"].shift(1)
    df["prev_age"] = df["age"].shift(1)
    df["prev_count"] = df["count"].shift(1)
    df["percent_change"] = np.where(
        df["age"] == df["prev_age"] + 1,
        (df["avg_release_speed"] - df["prev_velo"]) / df["prev_velo"],
        np.nan
    )
    df["weight"] = np.minimum(df["count"], df["prev_count"])
    df = df[["age", "year", "career_year", "percent_change", "weight"]].dropna()
    full_df.append(df)

full_df = pd.concat(full_df, ignore_index=True)

weighted_by_age = (
    full_df[full_df["age"] < 40]
    .groupby("age")
    .apply(lambda x: np.average(x["percent_change"], weights=x["weight"]))
)

fig, ax = plt.subplots(figsize=(10, 6))
ages = [int(a) for a in weighted_by_age.index]
ax.bar(ages, weighted_by_age.values, color=COLORS["FF"])
ax.set_xlabel("Age")
ax.set_ylabel("Weighted % Change in Fastball Velocity")
ax.set_xticks(ages)
ax.set_xticklabels([str(a) for a in ages], rotation=45)
ax.grid()
add_title_bar(fig, "Weighted % Change in Fastball Velocity by Age")
plt.savefig("assets/plots/weighted_change.png")
plt.close()
