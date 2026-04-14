import pandas as pd
import matplotlib.pyplot as plt
# number of pitchers in each year
counts = {}
df = pd.read_csv("data/full_pitchers.csv")
for year in range(2008, 2025):
    df[str(year)] = df.apply(lambda row: 1 if row['debut_year'] <= year <= row['retire_year'] else 0, axis=1)
    # print(f"Year: {year}, Number of Pitchers: {df[str(year)].sum()}")
    counts[year] = df[str(year)].sum()

years = list(counts.keys())
values = list(counts.values())

plt.figure(figsize=(10, 6))
plt.bar(years, values)
plt.xlabel("Year")
plt.ylabel("Number of Active Pitchers")
plt.title("Number of Active MLB Pitchers Over Time")
plt.grid()
plt.savefig("assets/plots/num_pitchers_by_year.png")