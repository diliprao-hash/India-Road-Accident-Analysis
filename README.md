[README.md](https://github.com/user-attachments/files/36580661/README.md)
# India Road Safety Atlas

An interactive Streamlit dashboard for exploring reported road accidents across 36 historical Indian states and union territories from 2016 to 2019. Built with Python, Pandas and Plotly.

## What changed from 2016 to 2019?

| Year | Reported accidents |
| --- | ---: |
| 2016 | 480,652 |
| 2017 | 464,910 |
| 2018 | 467,044 |
| 2019 | 449,002 |

Across the included regions, reported accidents fell by 31,650 (6.6%) over four years, with a small increase in 2018. Tamil Nadu recorded the highest count in 2019 (57,228). A count measures the number of reported accidents. Rates help compare regions with different population sizes, vehicle counts or road lengths.

## Run locally

Open a terminal in the folder containing `app.py`. With Python 3.11 installed, run the following on macOS or Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows PowerShell, use `py -3.11 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` for the first two commands.

Open [localhost:8501](http://localhost:8501). The map background needs internet access. No API key is required.

## Explore the dashboard

- Switch between counts, national shares and rates in the sidebar. Leave the region filter empty to include all 36 regions.
- Compare rankings on the map, follow annual trends, or compare individual states.
- Search and export the filtered CSV under **Data & quality**.

For example, select Telangana and 2019 to see 21,570 accidents, or 4.8% of the total. Switching to the population rate shows why missing values matter. Telangana has no population rate in this dataset for any of the four years.

## Data and limitations

The included `cleaned_road_accidents.csv` was prepared from `RA2019_A2.csv`. The original publisher, methodology and redistribution terms have not been independently verified. The national total row was excluded to avoid double counting. Six missing rates remain blank. Road-length rates end in 2018, with provisional figures for that year.

Map markers represent regions and do not identify crash locations. Historical reporting units may differ from current boundaries. These comparisons describe patterns and cannot establish their causes.

Dashboard code was developed with AI assistance.
