import os
import matplotlib.pyplot as plt
import pandas as pd

_2008 = {}
_2025 = {}

for file in os.listdir("data/pitchers/"):
    df = pd.read_csv(os.path.join("data/pitchers/", file))
    df = df.drop_duplicates(subset=["year"])
    for index, row in df.iterrows():
        if row["year"] == 2008:
            # add one to whatever the career year is
            _2008.update({row["career_year"]: _2008.get(row["career_year"], 0) + 1})
        elif row["year"] == 2025:
            _2025.update({row["career_year"]: _2025.get(row["career_year"], 0) + 1})

_2008_sum = sum(_2008.values())
_2025_sum = sum(_2025.values())

_2008_vals = [v / _2008_sum for v in _2008.values()]
_2025_vals = [v / _2025_sum for v in _2025.values()]    


fig, ax = plt.subplots(figsize=(10, 6))
ax.scatter(_2008.keys(), _2008_vals, label="2008", alpha=0.5)
ax.scatter(_2025.keys(), _2025_vals, label="2025", alpha=0.5)
ax.set_xlabel("Career Year")
ax.set_ylabel("Number of Pitchers")
ax.set_title("Distribution of Pitcher Career Lengths in 2008 vs 2025")
ax.legend()
plt.show()
