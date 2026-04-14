import time
from pybaseball import statcast
import pandas as pd
import warnings

warnings.filterwarnings(
    "ignore",
    message="errors='ignore' is deprecated"
)

def fetch_all_data():
    start_year = 2008 # no velos before 2008
    end_year = 2026
    for year in range(start_year, end_year + 1):
        df = pd.DataFrame()
        for month_idx in range(1, 11): # march through october
            print(f"\nFetching data for month {month_idx}...")
            for _retry in range(3):
                try:
                    data = statcast(start_dt=f"{year}-{month_idx:02d}-02", end_dt=f"{year}-{month_idx+1:02d}-01")
                    break
                except:
                    time.sleep(1)
                    continue
            if len(data) == 0:
                print(f"\nNo data for month {month_idx}, skipping...")
                continue
            print(f"\nLength of data for month {month_idx}: {len(data)}")
            data = data[["player_name", "pitch_type", "game_date", "release_speed", "pitcher"]]
            df = pd.concat([df, data], ignore_index=True)
        with open(f"data/raw/raw_{year}.csv", "w") as f:
            df.to_csv(f, index=False)

fetch_all_data()