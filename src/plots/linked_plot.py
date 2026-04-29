import pandas as pd
import altair as alt
import os
from theme import register_altair_theme, NAVY
register_altair_theme()

scatter_rows = []
traj_rows = []

for file in os.listdir("data/pitchers/"):
    df = pd.read_csv(os.path.join("data/pitchers/", file))
    df = df[df["pitch_type"] == "FF"]
    if df.empty:
        continue
    debut_year = df["year"].min()
    retire_year = df["year"].max()
    if debut_year is pd.NA or retire_year is pd.NA or debut_year is None or retire_year is None:
        continue
    if retire_year - debut_year < 10:
        continue

    pitcher = file.replace(".csv", "")
    velocity_debut = df[df["year"] == debut_year]["avg_release_speed"].mean()
    velocity_retire = df[df["year"] == retire_year]["avg_release_speed"].mean()
    career_length = retire_year - debut_year + 1

    scatter_rows.append({
        "pitcher": pitcher,
        "velocity_debut": velocity_debut,
        "velocity_retire": velocity_retire,
        "career_length": career_length,
    })

    traj = df.groupby("career_year")["avg_release_speed"].mean().reset_index()
    for _, row in traj.iterrows():
        traj_rows.append({
            "pitcher": pitcher,
            "career_year": row["career_year"],
            "velocity": row["avg_release_speed"],
        })

scatter_df = pd.DataFrame(scatter_rows)
traj_df = pd.DataFrame(traj_rows)

# selection — named so we can check store length in expressions
select_pitcher = alt.selection_multi(fields=["pitcher"], on="click", name="pitcher_sel")

# diagonal reference line (x=y), with explicit domain on both axes
ref_line_df = pd.DataFrame({"x": [82, 102], "y": [82, 102]})
ref_line = alt.Chart(ref_line_df).mark_line(color="gray", strokeDash=[4, 4]).encode(
    x=alt.X("x:Q", scale=alt.Scale(domain=[82, 102])),
    y=alt.Y("y:Q", scale=alt.Scale(domain=[82, 102])),
)

scatter = alt.Chart(scatter_df).transform_calculate(
    pitcher_name="split(datum.pitcher, '_')[1] + ' ' + split(datum.pitcher, '_')[0]"
).mark_circle(size=60, opacity=0.7).encode(
    x=alt.X("velocity_debut:Q", title="Debut Year Velocity (mph)",
            scale=alt.Scale(domain=[82, 102])),
    y=alt.Y("velocity_retire:Q", title="Retire Year Velocity (mph)",
            scale=alt.Scale(domain=[82, 102])),
    color=alt.condition(
        select_pitcher,
        alt.Color("career_length:Q", title="Career Length", scale=alt.Scale(scheme="blues"), legend=None),
        alt.value("lightgray")
    ),
    tooltip=[
        alt.Tooltip("pitcher_name:N", title="Pitcher"),
        alt.Tooltip("velocity_debut:Q", title="Debut Velocity (mph)", format=".1f"),
        alt.Tooltip("velocity_retire:Q", title="Retire Velocity (mph)", format=".1f"),
        alt.Tooltip("career_length:Q", title="Career Length (yrs)"),
    ]
).add_selection(
    select_pitcher
).properties(
    width=450,
    height=450,
)

avg_traj_df = traj_df.groupby("career_year")["velocity"].mean().reset_index()

avg_line = alt.Chart(avg_traj_df).mark_line(strokeWidth=3, opacity=0.9).encode(
    x=alt.X("career_year:Q", title="Career Year", axis=alt.Axis(format='d')),
    y=alt.Y("velocity:Q", title="Fastball Velocity (mph)", scale=alt.Scale(domain=[80, 102])),
    color=alt.value(NAVY)
).transform_filter(
    "length(data('pitcher_sel_store')) == 0"
)

ind_lines = alt.Chart(traj_df).mark_line(point=True, opacity=0.7).encode(
    x=alt.X("career_year:Q", title="Career Year", axis=alt.Axis(format='d')),
    y=alt.Y("velocity:Q", title="Fastball Velocity (mph)", scale=alt.Scale(domain=[80, 102])),
    color=alt.Color("pitcher:N", legend=None),
).transform_filter(
    "length(data('pitcher_sel_store')) > 0"
).transform_filter(
    select_pitcher
)

line = (avg_line + ind_lines).properties(
    width=450,
    height=450,
)

chart = (ref_line + scatter) | line

chart.save("assets/plots/linked_plot.json")
