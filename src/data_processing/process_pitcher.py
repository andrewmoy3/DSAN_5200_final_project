import pandas as pd
import os

def process_pitcher_year(id, year, career_year, birth_date):
    raw_data = pd.read_csv(f"data/raw/raw_{year}.csv")
    raw_pitcher_data = raw_data[raw_data["pitcher"] == id]

    pitcher_data = raw_pitcher_data.groupby("pitch_type").agg(
        count=("release_speed", "size"),
        avg_release_speed=("release_speed", "mean")
    ).reset_index()

    pitcher_data["avg_release_speed"] = pitcher_data["avg_release_speed"].round(2)
    pitcher_data["year"] = year
    pitcher_data["career_year"] = career_year
    
    try:
        birth_date = pd.to_datetime(birth_date)
        age = year - birth_date.year
    except:
        age = None
    pitcher_data["age"] = age

    return pitcher_data, len(raw_pitcher_data)

def process_pitcher(id, name, debut_year, retire_year, birth_date):
    # print("Processing pitcher", name, "with id", id)

    pitcher_data = pd.DataFrame()
    total_pitches = 0

    for career_year in range(retire_year - debut_year + 1):
        season = debut_year + career_year
        if season < 2008:
            continue
        year_data, pitch_count = process_pitcher_year(id, season, career_year + 1, birth_date)
        pitcher_data = pd.concat([pitcher_data, year_data], ignore_index=True)
        total_pitches += pitch_count

    return pitcher_data, total_pitches

# Finds average speed per year per pitch for all pitchers
for file in os.listdir("data/pitchers/"):
    os.remove(os.path.join("data/pitchers/", file))
pitchers_df = pd.read_csv("data/full_pitchers.csv")
i=0
for index, row in pitchers_df.iterrows():
    debut_year = int(row["debut_year"])
    retire_year = int(row["retire_year"])
    pitcher_data, total_pitches = process_pitcher(row["pitcher"], row["player_name"], debut_year, retire_year, row["birth_date"])
    last_name, first_name = row["player_name"].split(", ")
    pitcher_data.to_csv(f"data/pitchers/{last_name}_{first_name}.csv", index=False)
    i +=1
    print(i)
    # print(f"Total pitches for {row['player_name']} from {debut_year} to {retire_year}: {total_pitches}")