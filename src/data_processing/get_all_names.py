import os
import pandas as pd
from pybaseball import playerid_reverse_lookup
import requests

raw_data_folder = "data/raw/"

def get_all_pitcher_names():
    dfs = []
    for file in os.listdir(raw_data_folder):
        df = pd.read_csv(os.path.join(raw_data_folder, file))
        df = df[["pitcher", "player_name"]].dropna()
        
        dfs.append(df)

    all_data = pd.concat(dfs, ignore_index=True)
    unique_players = all_data.drop_duplicates(subset=["pitcher"])

    print("Total unique pitchers:", len(unique_players))
    unique_players.to_csv("data/pitchers.csv", index=False)
    return unique_players

def get_pitchers_info(id_list):
    players = playerid_reverse_lookup(id_list)
    players = players.drop(columns=["key_bbref", "key_fangraphs", "key_retro"])
    players.rename(columns={"mlb_played_first": "debut_year", "mlb_played_last": "retire_year"}, inplace=True)
    return players

def add_birth_year(mlbam_id):
    try:
        url = f"https://statsapi.mlb.com/api/v1/people/{int(mlbam_id)}"
        r = requests.get(url).json()
        birthday = r["people"][0]["birthDate"]
        name = r["people"][0]["fullName"]
        return birthday
    except:
        return None

if __name__ == "__main__":
    uniq_players = get_all_pitcher_names() # get unique pitchers from raw data
    ids = uniq_players["pitcher"].tolist() # convert to list of ids
    pitchers_info = get_pitchers_info(ids) # get debut and retire years for each pitcher using pybaseball
    full_df = pd.merge(uniq_players, pitchers_info, left_on="pitcher", right_on="key_mlbam", how="left").drop(columns=["key_mlbam"])

    # if pybaseball fails to get info, add debut and retire year manually
    # missing_info = full_df[full_df["debut_year"].isnull() | full_df["retire_year"].isnull()]
    # missing_ids = missing_info[["pitcher"]].values.flatten().tolist()
    # get_debuts_manual(full_df, missing_ids)

    for index, row in full_df.iterrows():
        print(index)
        mlbam_id = row["pitcher"]
        try:
            url = f"https://statsapi.mlb.com/api/v1/people/{int(mlbam_id)}"
            r = requests.get(url).json()
            birthday = r["people"][0]["birthDate"]
            full_df.at[index, "birth_date"] = birthday
            if r["people"][0]['primaryPosition']["name"] != "Pitcher":
                print(f"Warning: Player {row['player_name']} is not a pitcher")
                full_df.drop(index, inplace=True)
        except:
            pass

    # add birth year
    # full_df["birth_date"] = full_df["pitcher"].apply(add_birth_year)
    # full_df["birth_date"] = pd.to_datetime(full_df["birth_date"])

    full_df = full_df[full_df["retire_year"] > 2007]

    full_df.sort_values(by="debut_year", inplace=True)
    recent_df = full_df[full_df["debut_year"] >= 2008] # remove where debut_year is < 2008
    
    full_df.to_csv("data/full_pitchers.csv", index=False)
    recent_df.to_csv("data/recent_pitchers.csv", index=False)


