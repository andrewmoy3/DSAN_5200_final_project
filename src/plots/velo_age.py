import os
import matplotlib.pyplot as plt
import pandas as pd
from theme import apply_mpl_theme, COLORS, add_title_bar, int_axis
apply_mpl_theme()

num_thrown_times_velo = {}
num_thrown_by_age = {}

pitches = ["FF", "CH", "SL", "CU"]

for file in os.listdir("data/pitchers/"):
    df = pd.read_csv(os.path.join("data/pitchers/", file))
    df = df[df['pitch_type'].isin(pitches)]
    for index, row in df.iterrows():
        age = int(row["age"])
        pitch = row["pitch_type"]
        num_thrown = row["count"]
        weighted_sum = row["count"] * row["avg_release_speed"]
        if pitch not in num_thrown_by_age:
            num_thrown_by_age[pitch] = {}
        if pitch not in num_thrown_times_velo:
            num_thrown_times_velo[pitch] = {}

        num_thrown_by_age[pitch][age] = (
            num_thrown_by_age[pitch].get(age, 0) + num_thrown
        )

        num_thrown_times_velo[pitch][age] = (
            num_thrown_times_velo[pitch].get(age, 0) + weighted_sum
        )

        num_thrown_by_age[pitch][age] = num_thrown_by_age[pitch].get(age, 0) + num_thrown
        num_thrown_times_velo[pitch][age] = num_thrown_times_velo[pitch].get(age, 0) + weighted_sum

fig, ax = plt.subplots(figsize=(10, 6))
for pitch in pitches:
    avg_velo = {age_key: v / num_thrown_by_age[pitch].get(age_key, 1)
                for age_key, v in num_thrown_times_velo[pitch].items()
                if age_key < 40}
    ax.scatter(avg_velo.keys(), avg_velo.values(), label=pitch, color=COLORS[pitch])

ax.set_xlabel("Age")
ax.set_ylabel("Average Fastball Velocity (mph)")
ax.legend(pitches)
int_axis(ax, "x")
add_title_bar(fig, "Average Fastball Velocity by Age")
plt.savefig("assets/plots/velo_by_age.png")
plt.close()
