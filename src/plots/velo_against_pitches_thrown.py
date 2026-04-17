import pandas as pd
import json
import os

rows = []

for file in os.listdir('data/pitchers'):
    if not file.endswith('.csv'):
        continue
    pitcher_name = file.replace('.csv', '')
    df = pd.read_csv(f'data/pitchers/{file}')

    for year in df['year'].unique():
        if year < 2008 or year > 2025:
            continue
        year_df = df[df['year'] == year]

        total_pitches = int(year_df['count'].sum())

        ff_row = year_df[year_df['pitch_type'] == 'FF']
        if ff_row.empty:
            continue
        avg_velo = float(ff_row['avg_release_speed'].values[0])

        rows.append({
            'pitcher': pitcher_name,
            'year': int(year),
            'total_pitches': total_pitches,
            'avg_ff_velo': avg_velo,
        })

spec = {
    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
    "width": 550,
    "height": 450,
    "config": {
        "background": "lightgrey",
        "font": "Nunito Sans, sans-serif",
        "view": {"stroke": "transparent"},
        "axis": {
            "gridColor": "#8a9ab0",
            "labelColor": "#1a1a1a",
            "titleColor": "#1a1a1a",
            "domainColor": "#8a9ab0",
            "tickColor": "#8a9ab0",
        },
        "title": {"color": "#1a1a1a", "fontSize": 13, "font": "Nunito Sans, sans-serif"},
        "legend": {"labelColor": "#1a1a1a", "titleColor": "#1a1a1a", "fillColor": "lightgrey"},
    },
    "params": [
        {
            "name": "year_select",
            "value": 2015,
        },
        {
            "name": "pitcher_select",
            "select": {"type": "point", "fields": ["pitcher"], "on": "click"},
        },
    ],
    "data": {"values": rows},
    "transform": [{"filter": "datum.year == year_select"}],
    "mark": {"type": "circle", "size": 60, "opacity": 0.7},
    "encoding": {
        "x": {
            "field": "avg_ff_velo",
            "type": "quantitative",
            "title": "Avg Fastball Velocity (mph)",
            "scale": {"domain": [80, 105]},
        },
        "y": {
            "field": "total_pitches",
            "type": "quantitative",
            "title": "Total Pitches Thrown",
        },
        "color": {
            "condition": {"param": "pitcher_select", "empty": False, "value": "#1e3a5f"},
            "value": "#7db5d8",
        },
        "tooltip": [
            {"field": "pitcher", "type": "nominal"},
            {"field": "year", "type": "ordinal"},
            {"field": "total_pitches", "type": "quantitative"},
            {"field": "avg_ff_velo", "type": "quantitative"},
        ],
    },
}

with open('assets/plots/velo_against_pitches_thrown.json', 'w') as f:
    json.dump(spec, f)
