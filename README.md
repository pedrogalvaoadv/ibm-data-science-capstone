# Winning the Space Race with Data Science

**IBM Applied Data Science Capstone | Pedro Galvão**

This project examines historical Falcon 9 first-stage landing outcomes and develops a machine-learning classifier to estimate landing success. It reproduces the course workflow using fixed historical datasets rather than claiming current operational performance.

## Executive summary

| Finding | Result |
|---|---:|
| Falcon 9 launches in reconstructed API dataset | 90 |
| Successful landings | 60 (66.7%) |
| CCAFS SLC 40 launches | 55 |
| Test sample | 18 |
| Best cross-validation model | Decision tree (87.68%) |
| Held-out accuracy (all four models) | 83.33% (15/18) |

The API analysis gives a 66.7% aggregate success rate. Landing outcomes varied by site, orbit and mission history. All four models achieved the same held-out accuracy; the decision tree led cross-validation. These are retrospective course results, not a prospective flight-safety guarantee.

## Project workflow

| Course module / deliverable | Notebook | Supporting implementation |
|---|---|---|
| 1. Collect and clean SpaceX API data | [API collection and wrangling](01_API_and_wrangling.ipynb) | [collect_and_wrangle.py](collect_and_wrangle.py) |
| 1. Web scraping | [Historical Wikipedia scraping](02_Web_scraping.ipynb) | [scrape.py](scrape.py) |
| 2. EDA with visualization | [Visualization notebook](03_EDA_visualization.ipynb) | [analyze.py](analyze.py) |
| 2. EDA with SQL | [Ten SQL queries](04_EDA_SQL.ipynb) | [analyze.py](analyze.py) |
| 3. Interactive map | [Folium notebook](05_Folium.ipynb) | [visuals.py](visuals.py), [site map](assets/map35.html), [outcome map](assets/map36.html), [proximity map](assets/map37.html) |
| 3. Interactive dashboard | [Plotly Dash notebook](06_Dash.ipynb) | [visuals.py](visuals.py) |
| 4. Predictive classification | [Predictive analysis](07_Predictive_analysis.ipynb) | [analyze.py](analyze.py), [computed results](stats.json) |
| 5. Presentation | Data Science Capstone Project Report (PDF, submitted separately on Coursera) | Six EDA plots, ten SQL results, maps, dashboard views, model comparison and confusion matrix |

## Selected results

### Exploratory data analysis

![Flight number versus launch site](assets/eda18.png)

![Landing success by orbit](assets/eda20.png)

![Annual success rate](assets/eda23.png)

### Launch sites and dashboard

The Folium analysis groups individual landing records in red and green clusters and maps launch sites using the course coordinates. The proximity map calculates an example straight-line great-circle distance to the coastline. The Dash application supports site selection and payload-range filtering, with a pie chart and scatterplot.

![Launch site locations, static view](assets/map35.png)

![Dashboard site outcome, static view](assets/dash40.png)

![Dashboard payload analysis, static view](assets/dash41.png)

These images are **static views**, not live browser screenshots. The source files generate actual interactive Folium maps and a Dash app locally. GitHub's HTML preview does not execute Folium or Dash, so download/open the generated maps or run the application.

### Predictive analysis

| Classifier | Mean 10-fold CV accuracy | Test accuracy |
|---|---:|---:|
| Logistic regression | 84.64% | 83.33% |
| Support vector machine | 84.82% | 83.33% |
| Decision tree | **87.68%** | **83.33%** |
| K-nearest neighbors | 84.82% | 83.33% |

Decision-tree confusion matrix (rows: actual labels, columns: predicted labels, label order 0, 1):  

| Actual / predicted | Failure (0) | Success (1) |
|---|---:|---:|
| Failure (0) | 3 | 3 |
| Success (1) | 0 | 12 |

## Reproduce the workflow

Use Python 3.10+ and create a virtual environment. From the repository root:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python collect_and_wrangle.py
python analyze.py
python visuals.py
```

The archive files are included so data collection and enrichment can be reproduced without the live API. The first command reconstructs the 90 Falcon 9 rows and creates cleaned CSVs. The analysis runs all ten SQLite queries, regenerates six EDA charts, carries out grid search across four classifiers and writes machine-readable results. The last command produces the three interactive HTML maps and starts Dash at **http://127.0.0.1:8050**. Open the HTML maps under assets in your browser; press Ctrl+C to stop Dash.

To regenerate the static dashboard and map images, run `python static.py`. To attempt historical HTML scraping independently, run `python scrape.py` (requires access to the archived Wikipedia revision). You can also open the notebooks in Jupyter from the repository root.

## Data provenance

The course uses different historical snapshots for different lab objectives:

- API, wrangling, EDA and model: 90 Falcon 9 records through 2020.
- SQLite: 101 historical launch records (the supplied course CSV).
- Folium and Dash: 56 records in the interactive-analysis snapshot.

See [DATA_SOURCES.md](DATA_SOURCES.md) for original source URLs and the relationship among the snapshots. Data and lab context: IBM Skills Network Applied Data Science Capstone, SpaceX API, and historical Wikipedia launch records.

## Limitations and verification

- The archived Wikipedia page could not be fetched in the report-building environment. The scraping script is included for independent execution; the SQL analysis uses the supplied course CSV.
- The interactive maps and Dashboard need a working browser to capture actual UI screenshots; the presentation includes static views of the same data. Coastline proximity uses the example coordinates in the lab. Road, railway and city distances have not been independently established.
- The course model reproduces the 83-column model features, 80/20 random split, random state 2, and 10-fold cross-validation. Scaling before splitting follows the exercise but may leak information. For deployment, fit preprocessing strictly on training folds; validate on newer, chronologically held-out missions. Accuracy alone is not enough to support flight-risk decisions.
- The historical course snapshots may contain missing values or differing outcome definitions. Denominators are documented rather than combined.
