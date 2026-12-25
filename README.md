# Retail sales forecasting

How many customers might visit a store over the next six weeks? This project estimates daily sales and customer visits so a manager can plan shifts and compare opening schedules.

On a six-week historical test, the random forest reduced average daily sales error by **48.8%** compared with repeating the previous week. Its average error was 655 sales units per store per day, compared with 1,279 for the weekly rule and 670 for the LSTM.

[Project guide](Retail_Project_Guide.md) | [Slides](Project_Details/Retail_Forecasting.pptx) | [Report](reports/submission/Retail_forecasting.pdf) | [Model scores](reports/model_comparison.csv)

![Six-week sales and visit forecasts for Store 1](reports/submission/dashboard.png)

## Explore the work

1. [Check the data](notebooks/01_data_preparation.ipynb) and distinguish missing records from closures.
2. [Explore shopping patterns](notebooks/02_exploratory_analysis.ipynb) across weekdays, holidays and promotions.
3. [Train the random forest](notebooks/03_machine_learning.ipynb) and compare it with a weekly rule.
4. [Train the LSTM](notebooks/04_deep_learning.ipynb) and compare both models on the same dates.

## Set up and run

The original dataset, trained models and full forecast exports stay local. Obtain the four supplied CSV files from the retail forecasting assignment. DVC tracks file versions here without providing a public data download.

Use Python 3.13 (tested locally with 3.13.3). Put `train.csv`, `test.csv`, `store.csv`, and `sample_submission.csv` in `data/raw/`. From the project folder, create an environment and install the project packages:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Select the project .venv as your notebook kernel. Run all cells in each notebook in order.

## Forecast results

Validation covers 20 June through 31 July 2015. The baseline repeats the previous week's sales. The forest and LSTM use the same 42-day period.

| Model | MAE | RMSE | WAPE (%) |
|---|---:|---:|---:|
| Weekly baseline | 1,279.17 | 1,938.34 | 21.31 |
| Random forest | 654.61 | 1,004.01 | 10.90 |
| LSTM | 670.49 | 1,031.79 | 11.17 |

Lower errors are better. MAE averages the size of each mistake. RMSE gives more weight to large misses. WAPE divides the total absolute error by total actual sales. `reports/submission.csv` contains the forest predictions after running Notebook 03 for the supplied test calendar. `reports/model_comparison.csv` contains the comparison metrics.

## Verify the project

After all four notebooks finish, run these commands from the project folder.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m dvc status
```

The tests check calendar uploads, closures, forecast IDs and all 41,088 dashboard predictions. Notebook 03 replaces the comparison table, so rerun Notebook 04 to restore the LSTM row.

## How the dates work

The validation period covers 42 days for 1,115 stores. The supplied forecast calendar covers 48 days for 856 stores. The dashboard defaults to the first 42 days. Both models use sales from 49 to 98 days earlier, so even the last forecast uses sales available before the forecast begins. The evaluation assumes the opening schedule, promotions and holidays are known in advance. Unexpected closures can increase real-world errors.

## Track model runs

Notebook 03 registers the evaluation and refitted forests as separate versions of `RetailForest`. It checks the refitted version against all test predictions. Launch MLflow from the project folder.

~~~powershell
.\.venv\Scripts\mlflow.exe ui --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000
~~~

Open http://127.0.0.1:5000 and select Models, then RetailForest. Notebook logs are in logs/project.log. The models folder holds timestamped forests and LSTM checkpoints. The dashboard uses the fixed forest_refit.joblib copy.

## Dashboard

Run Notebook 01 and Notebook 03, then start the dashboard from the project folder:

```powershell
.\.venv\Scripts\python.exe app\app.py
```

Open `http://127.0.0.1:5080`. Choose a store and a forecast period, or download a calendar template, edit its flags, and upload it to see a scenario forecast.

## Report and supporting evidence

- [Six weeks of retail sales](reports/submission/Retail_forecasting.pdf) covers the analysis, LSTM design, results and limitations.
- [Dashboard](reports/submission/dashboard.png) shows the 42-day forecast for Store 1.
- [MLflow registry](reports/submission/mlflow.png) shows both forest versions.
- [DVC output](reports/submission/dvc.png) shows the original local data versions. Their Git tags stay in the development repository.

The 42-day evaluation covers one summer period. Test other periods before generalizing the ranking. The app uses a fixed calendar starting 1 August 2015. It cannot forecast current dates without updated data and training. Promotion scenarios do not establish causality.
