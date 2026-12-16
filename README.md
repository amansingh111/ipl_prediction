# IPL match winner · Flask and scikit-learn

A post-toss demo, not a forecasting advantage. Enter two different historical team names and the toss result. The model predicts which side wins, not a score.

## Review of eeca5c0
The old script imported pickle after first use, encoded a dictionary as an array then indexed it by team name, and could overwrite the target when a team ID was 0 or 1. The form reversed bat/field and supplied a side number where training expected a team ID. Missing CSV, model files and misplaced templates prevented a fresh checkout from running. A single feature builder now puts the toss winner first, with the other team second. Random forest uses one-hot encoded categories. No pickle downloads.

## Evidence
The original forest trained on its test rows. Here 986 matches through 29 April 2023 fit the evaluation pipeline. The next 248 through 31 May 2026 scored 126/248 (50.81%). Always predicting the training majority scored 127/248 (51.21%). This model does not beat that baseline. A separate clone fits all 1,234 matches for serving only. Franchise aliases are separate and no player form or venue features are included. The shipped classifier replaces the earlier comparison of three algorithms.

## Data
Contains information from [Cricsheet](https://cricsheet.org/), made available under the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). matches.csv is a derived table of dates, IDs, teams, toss and outcome. Of 1,243 records, 9 without a winner or eliminator winner were excluded. To refresh, download [IPL JSON](https://cricsheet.org/downloads/ipl_json.zip), run python prepare.py ipl_json.zip and restart. Metrics will change.

## POST /predict_api
~~~json
{"team1":"Mumbai Indians","team2":"Chennai Super Kings","toss_winner":"team1","toss_decision":"bat"}
~~~
Use team1, team2 or an exact participating name for toss_winner. Decision is bat or field. Response field prediction contains the winning team estimate.

## Run locally (Python 3.12)
From this folder on Windows PowerShell:
~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe model.py
.\.venv\Scripts\python.exe app.py
~~~
Open http://127.0.0.1:5000/ and stop with Ctrl+C. Run one project at a time. On Linux use python3.12 -m venv .venv and .venv/bin/python instead. The bundled CSV trains in memory on startup. No keys or model downloads needed. GET /health returns status ok. POST /predict accepts form data. Send JSON to /predict_api with the exact field names shown above. Validation failures return 400, wrong media type 415, oversized requests 413. The development server is for local use only.
