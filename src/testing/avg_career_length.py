import os
import matplotlib.pyplot as plt
import pandas as pd

career_lengths = {} # {year: {career_length: count}}
for file in os.listdir("data/pitchers/"):
    df = pd.read_csv(os.path.join("data/pitchers/", file))
    df = df.drop_duplicates(subset=["year"])
    debut_year = df["year"].min()
    career_length = df["career_year"].max() 
    if debut_year not in career_lengths:
        career_lengths[debut_year] = {}
    career_lengths[debut_year][career_length] = career_lengths[debut_year].get(career_length, 0) + 1

percentages = {} # {year: {career_length: percentage}}
max_len = 10
for max_career_length in range(1, max_len + 1):
    for year, lengths in career_lengths.items():
        num_pitchers = sum(lengths.values()) # num pitchers that debuted in {year}
        # if career length < = max_career_length, add to count 
        if max_career_length == max_len:
            sum_max_career_length = sum(count for length, count in lengths.items() if length >= max_career_length)
        else:
            sum_max_career_length = sum(count for length, count in lengths.items() if length == max_career_length)
        percent_sum_max = (sum_max_career_length / num_pitchers) * 100 # divide to find percentage that retired within max_career_length years
        if year not in percentages:
            percentages[year] = {}
        percentages[year][max_career_length] = percent_sum_max

        # print(f"Debut Year: {year}, Total Pitchers: {num_pitchers}")
        # print(f"Career Length <= {max_career_length} Years: {sub_max_career_length}, Percentage: {percent_sub_max:.2f}%")
grouped = {}

for year, lengths in career_lengths.items():
    grouped[year] = {
        "1-2": lengths.get(1, 0) + lengths.get(2, 0),
        "3-4": sum(lengths.get(i, 0) for i in range(3, 5)),
        "5-7": sum(lengths.get(i, 0) for i in range(5, 7)),
        "8+": sum(lengths.get(i, 0) for i in range(8, 15))  
    }

years = sorted(grouped.keys())
bottom = [0] * len(years)

colors = {
    "1-2": "#d73027",   # red (short careers)
    "3-4": "#fc8d59",
    "5-7": "#91bfdb",
    "8+": "#4575b4"    # blue (long careers)
}

plt.figure(figsize=(12, 7))

for key in ["1-2", "3-4", "5-7", "8+"]:
    values = [grouped[year][key] for year in years]
    plt.bar(years, values, bottom=bottom, label=key, color=colors[key])
    bottom = [bottom[i] + values[i] for i in range(len(values))]

plt.xlabel("Debut Year")
plt.ylabel("Percentage of Pitchers")
plt.title("How Long Do Pitchers Last?")
plt.legend(title="Career Length")
plt.grid(axis='y')
plt.savefig("assets/plots/career_length.png")
# ### X AXIS: DEBUT YEAR
# ### Y AXIS: PERCENTAGE OF PITCHERS WITH CAREER LENGTH <= X YEARS
# plt.figure(figsize=(10, 6))
# plt.scatter(percentages.keys(), percentages.values(), color='blue')
# plt.xlabel("Debut Year")
# plt.ylabel(f"Percentage of Pitchers with Career Length <= {max_career_length} Years")
# plt.title(f"Percentage of Pitchers with Career Length <= {max_career_length} Years by Debut Year")
# plt.grid()
# plt.show()
# plt.savefig("assets/plots/percent_pitchers_retired.png")

# ### X AXIS: CAREER LENGTH
# ### Y AXIS: PERCENTAGE OF PITCHERS FROM DEBUT YEAR 2008 THAT RETIRED 
# years = [2008, 2017]
# plt.figure(figsize=(10, 6))
# for year in years:
#     career_length_counts = career_lengths[year]
#     total_pitchers = sum(career_length_counts.values())
#     percentages = {length: (count / total_pitchers) * 100 for length, count in career_length_counts.items()}
#     plt.scatter(percentages.keys(), percentages.values())
# plt.xlabel("Career Length (Years)")
# plt.ylabel("Percentage of Pitchers from 2008 Debut Year")
# plt.title("Percentage of Pitchers from 2008 Debut Year by Career Length")
# plt.grid()
# plt.show()


# ### NUMBER OF PITCHERS THAT RETIRE AFTER 1 YEAR, 2 YEARS, 3 YEARS, ETC. FOR PITCHERS DEBUTING IN 2008 VS 2017
# ### X AXIS: CAREER LENGTH
# ### Y AXIS: NUMBER OF PITCHERS
# fig, ax = plt.subplots(figsize=(10, 6))
# years = [2008, 2017]
# for year, lengths in career_lengths.items():
#     if year in years:
#         ax.scatter(lengths.keys(), lengths.values(), label=year, alpha=0.5)
# ax.set_xlabel("Career Year")
# ax.set_ylabel("Number of Pitchers")
# ax.set_title("Distribution of Pitcher Career Lengths")
# ax.legend()
# plt.show()

### BAR CHART 
### X AXIS: DEBUT YEAR
### Y AXIS: PERCENTAGE OF PITCHERS WITH CAREER LENGTH <= X YEARS
### COLOR: DIFFERENT COLORS FOR DIFFERENT CAREER LENGTHS
