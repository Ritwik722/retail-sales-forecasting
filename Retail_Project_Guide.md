# Retail sales forecasting

A store manager needs to plan shifts for the next six weeks. How many customers might arrive each day? How much might they spend? This project uses past shop records and a planned calendar to estimate both amounts.

### A first look at Store 1

For 1 August through 11 September 2015, the model expects 152,225 in sales and 17,612 visits over 42 days. The store plans to open on 36 days. The figures below come from the daily dashboard download, rounded to whole numbers.

| Date | What the forecast says |
|---|---|
| 1 August | The store expects 467 visits and 4,220 in sales. |
| 2 August | The calendar says the store will close. Both estimates are zero. |
| 3 August | A promotion is scheduled. The store expects 602 visits and 5,680 in sales. |

A manager could review checkout staffing for 3 August first. The daily figures cannot tell us the busiest hour. Sales measure the amount customers spend, before subtracting costs. The original tables do not specify a currency.

### Where to start without running code

| Your question | Open this in the project folder |
|---|---|
| What did the project find? | Read reports/submission/Retail_forecasting.pdf for the short report. |
| What does the app look like? | Open reports/submission/dashboard.png like a photo. It shows the Store 1 example. |
| What will my store need? | Open reports/forest_test.csv in a spreadsheet. Filter Store to your shop number and sort Date from earliest to latest. |
| How do I find a file? | A slash separates folders. For reports/forest_test.csv, open reports and then select forest_test.csv. |

> This is a historical demonstration. The forecast starts on 1 August 2015. To use it today, the project needs recent sales, a new calendar and another round of training and testing.

## How to read the original records

The data/raw folder contains the four source files. A CSV is a plain table you can open in a spreadsheet. Each column answers one question. In the sales history, one row describes one store on one date.

### The four starting files

| File in data/raw | What it tells you |
|---|---|
| train.csv | 1,017,209 daily records from 1,115 stores. This is where the project learns how sales and visits changed in the past. |
| store.csv | One description per shop. It gives the store type, range of products, nearby competition and longer promotion programmes. |
| test.csv | 41,088 rows covering 856 stores for 48 days, from 1 August to 17 September 2015. The calendar gives the plans. Sales and visits are the unknowns. |
| sample_submission.csv | A template for the final answer. Its zeroes are placeholders. The project fills in one sales estimate for each Id. |

### Read one row from train.csv

The first record describes Store 1 on Friday, 31 July 2015. The store opened and ran a promotion. It recorded 5,263 in sales and 555 customer visits. Dividing sales by visits gives an average of about 9.48 per visit.

| Column | Meaning |
|---|---|
| Store and Id | Store identifies a shop. Id identifies one request for a forecast. One shop can have many different Id values. |
| Date and DayOfWeek | The trading date and the day number. Monday is 1 and Sunday is 7. |
| Open and Promo | 1 means yes and 0 means no. A promotion is a special offer. |
| StateHoliday and SchoolHoliday | The original StateHoliday column uses 0 for none, a for a public holiday, b for Easter and c for Christmas. SchoolHoliday uses 1 or 0. |
| Sales and Customers | The money taken and the number of visits that day. The same shopper can visit more than once. |

> Keep the original files unchanged. If you want to experiment, use a copy of the calendar you download from the dashboard.

## How the project checks the data

A notebook is a document that combines explanations, calculations and charts. You can read the saved results without running the calculations. The notebooks folder contains four files ending in .ipynb.

### 01_data_preparation.ipynb

This notebook checks dates, store numbers and missing information. A shop can close and record zero sales. When an entire row is missing, we do not know what happened that day. Treating both cases as zero would make demand look too low.

The notebook flags unusually high sales for review and keeps them in the history. It estimates 11 missing opening entries from similar days at the same store, using the weekday and holiday status.

| File in data/processed | What to look for |
|---|---|
| store_clean.csv | Store information with extra columns that identify gaps. An unknown competitor distance remains unknown. |
| test_clean.csv | The forecast calendar. OpenWasMissing marks an original gap and OpenEstimate gives the opening status the app uses. |
| store_date_coverage.csv | The first and last recorded dates, days reported and days missing for each store. Check this file when a shop appears to have unusually low sales. |

### 02_exploratory_analysis.ipynb

This notebook asks what varied across stores and dates before the final six weeks. It compares similar groups to avoid misleading conclusions.

| Question | What the comparison showed |
|---|---|
| Did sales fall? | Across reporting stores, daily sales fell 13.22% in July to December 2014 compared with the same months of 2013. For the same 934 stores with continuous records, they rose 2.51%. |
| Did offers attract shoppers? | On comparable open days, sales were 39.59% higher and visits were 20.33% higher during promotions. The comparison matches the same shop, month, weekday and school holiday status. |

> A promotion may fall on a day when demand would already be high. Compare similar stores and track profit after discounts before extending an offer.

## How the forecasts work

A model is a method for turning information into an estimate. Training means giving the method past examples with known answers so it can learn useful patterns.

### 03_machine_learning.ipynb

The notebook starts with a simple rule. To predict future Mondays, repeat the last known Monday’s sales. A stronger method should make smaller mistakes than this rule.

The Random Forest combines 24 decision trees. Each tree asks questions about earlier sales and the planned day. For example, is the store open? Is there a promotion? What did similar weekdays look like? The forest averages the estimates and predicts sales and customer visits.

The notebook tests two levels of detail for the trees, checks the likely range of errors, then measures performance on dates it kept aside. Finally, it learns again from the available history and saves the dashboard model.

### 04_deep_learning.ipynb

LSTM stands for long short-term memory. It is a method that reads a sequence in order and learns which earlier information helps it make a prediction.

| Step | Example for a Monday forecast |
|---|---|
| Choose earlier dates | Take eight earlier Mondays, from 98 to 49 days before the target. Even the last day of the 48-day calendar can then use known sales. |
| Describe each Monday | Include sales and whether the store was open, ran an offer or had a missing record. Keep a missing record distinguishable from zero sales. |
| Learn from examples | The notebook puts sales on a common scale from −1 to 1, then trains a two-layer model on 180,000 examples over six passes. |
| Make a prediction | Combine the pattern from those Mondays with the planned calendar. Convert the sales estimate back to the original scale. |

> The LSTM estimates sales only. The dashboard uses the forest because it produced a smaller average sales error in this test and also estimates customer visits.

## How to judge the results

The project hides six weeks of known results from 20 June to 31 July 2015. It makes predictions and compares them with what actually happened. This gives 46,830 daily comparisons across 1,115 stores. This check is called validation.

### Read reports/model_comparison.csv

Suppose a shop records 1,000 and the model predicts 900. The mistake is 100. Predicting 1,100 also misses by 100. The first measure below averages the size of all these mistakes, so overestimates and underestimates cannot cancel each other out.

| Method | Mean absolute error (MAE) | RMSE | WAPE |
|---|---|---|---|
| Repeat last week | 1,279.17 | 1,938.34 | 21.31% |
| Random Forest | 654.61 | 1,004.01 | 10.90% |
| LSTM | 670.49 | 1,031.79 | 11.17% |

MAE is the average amount missed per store per day. RMSE, or root mean squared error, gives extra weight to large mistakes. WAPE, or weighted absolute percentage error, divides the sum of all absolute mistakes by total actual sales.

The forest reduced the average daily error by about 16 sales units per store compared with the LSTM. The gap is small. Test other seasons before choosing a long-term winner.

### Find the actual forecast files

| File in reports | Which question does it answer? |
|---|---|
| forest_test.csv | What does the dashboard expect for each store and date? It includes Id, Store, Date, Sales and Customers. |
| lstm_test.csv | What did the second method predict? Match its Id to test.csv for the store and date. |
| submission.csv | Which sales estimates go on the final answer sheet? This file holds just Id and the forest’s Sales prediction. |

> Validation uses dates with known answers. The three forecast files cover 41,088 later requests without actual sales in test.csv. Their results cannot tell us how accurate those later forecasts were.

## How to use the dashboard

The dashboard is a page that displays predictions and lets you change the store calendar. If you only want to see the page, open reports/submission/dashboard.png. The picture works even when the app is off.

### Try closing Store 1 for a day

1. With the dashboard running, open http://127.0.0.1:5080 on the same computer. Choose Store 1 and 42 days. Run the forecast and save the forecast CSV.

2. Download the calendar. Keep the original and edit a copy. Find 2015-08-03 and change Open from 1 to 0. Save as a CSV with all 42 dates unchanged.

3. Select the edited calendar on the dashboard. Run the forecast for the same store and period. Download the new forecast and compare the two rows for 3 August.

4. The original plan predicted about 5,680 in sales and 602 visits. The closed-day plan gives zero for both. Run without a file to restore the original schedule.

### What can I change?

| Calendar column | What the dashboard expects |
|---|---|
| Date | Keep each date once, in year-month-day order. The app gets the weekday and weekend from the date. |
| Open and Promo | Use 1 for an open store or a planned offer. Use 0 for a closure or no offer. |
| StateHoliday and SchoolHoliday | In the dashboard template both use 1 for yes and 0 for no. The original data uses letter codes for some holidays. |

### What makes the page work?

| File | Job |
|---|---|
| app/templates/index.html | Controls what appears on screen, including the store selector, charts and download links. |
| app/app.py | Checks the uploaded dates and values, loads the saved model and calculates daily estimates. |
| tests/test_dashboard.py | Checks a closure, rejects invalid entries and compares dashboard results with all 41,088 forecast rows. |

> The dashboard estimates store totals. It cannot predict exactly which products will sell or which hour will need the most staff.

## Where to find charts and evidence

Open a PNG file like a photo. Each chart in reports/figures answers a different question. Start with the one that matches what you want to know.

| Chart in reports/figures | How to read it |
|---|---|
| eda_distribution.png | Shows how often different sales amounts occurred on open days. Taller bars mean more days in that sales range. |
| eda_coverage.png | Shows how the number of reporting stores changed. Check it before interpreting a drop in total sales. |
| eda_seasonality.png | Compares sales across months. Look for peaks that repeat at a similar time of year. |
| eda_weekday.png | Compares trading by weekday. Check opening patterns when explaining low weekend sales. |
| eda_promotions.png | Compares similar days with and without offers. Read the changes in visits and spending alongside sales. |
| eda_holidays.png | Shows sales before, during and after holidays. Closures can lower the average on the holiday itself. |
| eda_store_comparison.png | Compares product ranges and distances to competitors. A busy location can attract both shoppers and competitors. |

### The submission folder

| File in reports/submission | Why someone might open it |
|---|---|
| Retail_forecasting.pdf | A four-page account of the business question, methods, results and limitations. |
| dashboard.png | A picture of the six-week example, useful for a presentation when the app is offline. |
| dvc.png | Shows two versions of the data. The second adds the store coverage table. |
| mlflow.png | Shows two saved forest versions. The first supports evaluation. The second uses the available history for forecasting. |

> reports/Retail-dashboard.zip is a private package for running the dashboard separately. It includes a model, a calendar and 98 days of store history. The public project files may omit this archive.

## Files that keep the project running

These files help someone maintain or repeat the work. You can read the results without opening the saved models or installing any software.

### Saved models and records

| Name | Purpose |
|---|---|
| models/forest_refit.joblib | The dashboard loads this trained forest. It can make predictions without learning everything again. |
| models/forest_20261220_205906.joblib | A dated copy of the forest. The digits identify when the project saved it. A later run creates a different filename. |
| models/lstm_20261220_210105.pt | A dated copy of the LSTM’s learned settings and the numbers used to scale sales. Notebook 04 checks it by loading it again. |
| logs/project.log | A running diary of data checks, training steps and saved results. Look here if a run stops unexpectedly. |
| mlflow.db and mlruns/ | The database records experiments and scores. The folder stores model files and examples. MLflow connects these records to the two RetailForest versions. |

### Setup and version history

| Name | Purpose |
|---|---|
| README.md | The project introduction, setup steps and instructions to start the dashboard. Read it first if you want to run the project. |
| requirements.txt and .venv/ | The text file lists the software and versions needed. The hidden folder holds the installed tools on the local computer. |
| .git/ and .gitignore | Git records saved versions of the project. The ignore list tells it which local files to leave out. |
| data/raw.dvc and data/processed.dvc | Small records that identify versions of the original and cleaned data. They do not contain the full tables. |
| .dvc/config and .dvc/ | DVC keeps track of data versions. The configuration file holds settings. Its local storage helps restore previous data when available. |
| data/.gitignore and .dvc/.gitignore | These lists keep local data and temporary tracking files out of the shared code history. |

> To repeat the work, follow README.md and run notebooks 01 through 04 in order. The dashboard needs the cleaned calendar and the saved forest. A copy of the code alone may lack those files.
