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
        career = int(row["career_year"])
        pitch = row["pitch_type"]
        num_thrown = row["count"]
        weighted_sum = row["count"] * row["avg_release_speed"]
        if pitch not in num_thrown_by_age:
            num_thrown_by_age[pitch] = {}
        if pitch not in num_thrown_times_velo:
            num_thrown_times_velo[pitch] = {}

        num_thrown_by_age[pitch][career] = (
            num_thrown_by_age[pitch].get(career, 0) + num_thrown
        )

        num_thrown_times_velo[pitch][career] = (
            num_thrown_times_velo[pitch].get(career, 0) + weighted_sum
        )

        num_thrown_by_age[pitch][career] = num_thrown_by_age[pitch].get(career, 0) + num_thrown
        num_thrown_times_velo[pitch][career] = num_thrown_times_velo[pitch].get(career, 0) + weighted_sum

fig, ax = plt.subplots(figsize=(10, 6))
for pitch in pitches:
    avg_velo = {career_key: v / num_thrown_by_age[pitch].get(career_key, 1)
                for career_key, v in num_thrown_times_velo[pitch].items()
                if career_key < 40}
    ax.scatter(avg_velo.keys(), avg_velo.values(), label=pitch, color=COLORS[pitch])

ax.set_xlabel("Career Year")
ax.set_ylabel("Average Fastball Velocity (mph)")
ax.legend(pitches)
int_axis(ax, "x")
add_title_bar(fig, "Average Fastball Velocity by Career Year")
plt.savefig("assets/plots/velo_by_career.png")
plt.close()