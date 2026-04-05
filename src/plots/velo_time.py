import os
import sys
import pandas as pd
import matplotlib.pyplot as plt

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


def scatter(df, pitch_code):
    row = df.loc[pitch_code]
    plt.figure(figsize=(10, 6))
    plt.scatter(row.index, row.values, color='blue')
    plt.title(f"Average Release Speed of {pitch_names[pitch_codes.index(pitch_code)]} Over Time")
    plt.xlabel("Year")
    plt.ylabel("Average Release Speed (mph)")
    plt.xticks(rotation=45)
    plt.grid()
    plt.tight_layout()
    plt.savefig(f"assets/plots/{pitch_code}_velocity_over_time.png")
    plt.close()

if __name__ == "__main__":
    # load data if argument exists, otherwise load from csv
    if len(sys.argv) > 1:
        df = concat_yearly_averages(load=True)
    else:
        df = concat_yearly_averages(load=False)

    plot_codes = ["FF", "CH", "SL", "CU"]
    for pitch_code in plot_codes:
        scatter(df, pitch_code)