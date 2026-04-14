import os
import matplotlib.pyplot as plt
import pandas as pd

pitches_thrown = {} # {year: {age: count of pitches thrown by all pitchers of that age in that year}}
for file in os.listdir("data/pitchers/"):
    df = pd.read_csv(os.path.join("data/pitchers/", file))
    # count total pitches thrown by each age in each year
    for index, row in df.iterrows():
        age = row["age"]
        career = row["career_year"]
        year = row["year"]
        count = row["count"]
        if year not in pitches_thrown:
            pitches_thrown[year] = {}
        pitches_thrown[year][career] = pitches_thrown[year].get(career, 0) + count

plt.scatter(pitches_thrown[2008].keys(), pitches_thrown[2008].values(), label="2008", alpha=0.5)
plt.scatter(pitches_thrown[2025].keys(), pitches_thrown[2025].values(), label="2025", alpha=0.5)
plt.xlabel("Career Length (Years)")   
plt.ylabel("Number of Pitches Thrown")
plt.title("Number of Pitches Thrown by Career Length in 2008 vs 2025")
plt.legend()
plt.show()