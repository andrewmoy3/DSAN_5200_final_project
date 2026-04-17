import os
import sys
import pandas as pd
import matplotlib.pyplot as plt

folder = "data/pitchers/"

desired_pitches = ["FF", "CH", "SL", "CU"]
def load_pitchers(load=False):
    MIN_PITCHES = 5000
    if load:
        full_df = pd.DataFrame()
        for pitcher_file in os.listdir(folder):
            path = os.path.join(folder, pitcher_file)
            try:
                data = pd.read_csv(path)
            except Exception as e:
                continue
            total_pitches = data["count"].sum()
            if total_pitches < MIN_PITCHES:
                continue
            data = data[data["pitch_type"].isin(desired_pitches)]
            last_name, first_name = pitcher_file.replace(".csv", "").split("_")
            data["pitcher"] = f"{first_name} {last_name}"
            full_df = pd.concat([full_df, data], ignore_index=True)
        full_df.to_csv("data/processed/pitcher_yearly_velo.csv", index=False)
    else:
        full_df = pd.read_csv("data/processed/pitcher_yearly_velo.csv")

    return full_df

if __name__ == "__main__":
    # load data if argument exists, otherwise load from csv
    if len(sys.argv) > 1:
        df = load_pitchers(load=True)
    else:
        df = load_pitchers(load=False)

    df = df.fillna(0)
    df.to_json("assets/data/bubbles.json", orient="records")
