import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
from theme import apply_mpl_theme, COLORS, add_title_bar, int_axis
apply_mpl_theme()

folder = "data/raw/"

pitch_codes = ["FF", "CU", "CH", "FC", "EP", "FO", "KN", "KC", "SC", "SI", "SL", "FS", "FT", "ST", "SV", "SIFT", "CUKC"] 
pitch_names = ["4-Seamer", "Curveball", "Changeup", "Cutter", "Eephus", "Forkball", "Knuckleball", "Knuckle-curve", "Screwball", "Sinker", "Slider", "Splitter", "2-Seamer", "Sweeper", "Slurve", "Sinker", "Curveball"]

df = pd.DataFrame(index=pitch_codes)

def concat_yearly_averages(load=False):
    if load:
        df = pd.DataFrame(index=pitch_codes)
        # load every year of raw data
        for file in os.listdir(folder):
            year = file.replace("raw_", "").replace(".csv", "")
            print(f"Loading data from {year}...")
            pitches = pd.read_csv(os.path.join(folder, file))
            pitches = pitches[["pitch_type", "release_speed"]].dropna()
            pitches = pitches[pitches["release_speed"] > 0] 
            avg = pitches.groupby("pitch_type")["release_speed"].mean().reset_index()
            avg.set_index("pitch_type", inplace=True)
            avg.rename(columns={"release_speed": year}, inplace=True)
            df = df.join(avg, how="outer")

        sorted_years = sorted(df.columns, key=lambda x: int(x))
        df = df[sorted_years]
        df.to_csv("data/processed/avg_yearly_velos.csv")
    else:
        df = pd.read_csv("data/processed/avg_yearly_velos.csv", index_col=0)
    return df


def scatter(df, plot_codes):
    from theme import add_title_bar, int_axis
    fig, ax = plt.subplots(figsize=(10, 6))
    legend_labels = []
    for pitch_code in plot_codes:
        row = df.loc[pitch_code]
        pitch_name = pitch_names[plot_codes.index(pitch_code)]
        legend_labels.append(pitch_name)
        ax.scatter([int(y) for y in row.index], row.values, color=COLORS.get(pitch_code, COLORS["accent"]))
    ax.set_xlabel("Year")
    ax.set_ylabel("Average Release Speed (mph)")
    ax.legend(legend_labels)
    ax.tick_params(axis='x', rotation=45)
    ax.grid()
    int_axis(ax, "x")
    add_title_bar(fig, "Average Release Speed Over Time")
    plt.savefig(f"assets/plots/pitch_velo_over_time.png")
    plt.close()

if __name__ == "__main__":
    # load data if argument exists, otherwise load from csv
    if len(sys.argv) > 1:
        df = concat_yearly_averages(load=True)
    else:
        df = concat_yearly_averages(load=False)

    plot_codes = ["FF", "CH", "SL", "CU"]
    scatter(df, plot_codes)
