# Why do patients miss medical appointments?

A case study on 110,516 real appointments from a clinic system in Brazil: what predicts a no-show, and what a clinic could test to reduce it.

## The answer in one number

**Appointments booked 8 or more days ahead are 36% of all bookings but 57% of all no-shows** (32.1% of them are missed, against 4.6% for same-day appointments).(32.1% is the no-show rate for all bookings made 8 or more days ahead; 33.0% is for the 31+ day group only.)

## Start here (3 minutes)

1. Read the four charts below, each with its "so what".
2. Open the one table that carries the method: [`outputs/tables/odds_ratios.csv`](outputs/tables/odds_ratios.csv) (adjusted odds ratios).
3. Optional: the [live dashboard](https://healthcare-appointments-analysis-ncq6hvzewgdys9yhnryv57.streamlit.app/) for the same results, filterable. The notebooks (`notebooks/01` to `04`) are the evidence behind everything here.

## The evidence

**1. Waiting time is the strongest pattern.** No-show rises from 4.6% (same day) to 33.0% (31+ days). Bars show 95% confidence intervals.

<img src="outputs/figures/06_no_show_by_lead_time.png" alt="No-show rate by waiting time" width="680">

> **So what:** start any no-show effort with appointments booked a week or more ahead, not with the whole schedule.

**2. Where the no-shows come from.** Same-day visits are 34.9% of appointments but only 8.0% of no-shows; bookings 8+ days ahead are 36.0% of appointments and 57.1% of no-shows.

<img src="outputs/figures/12_share_of_noshows_by_lead.png" alt="Share of appointments and no-shows by waiting time" width="680">

> **So what:** a confirmation call or reminder for these bookings reaches most of the problem with the fewest contacts. Test it on this group first.

**3. Who is at highest risk.** Ages 5-34 booked 15+ days ahead miss 36-41%; ages 50+ top out at 26% even with the longest waits.

<img src="outputs/figures/13_risk_heatmap.png" alt="No-show rate by age group and waiting time" width="680">

> **So what:** if reminders are limited, prioritise younger patients with long waits (for children, the contact is probably a parent).

**4. The SMS result looks backwards until you control for waiting time.** Raw, SMS recipients miss more (27.6% vs 16.7%), because no same-day appointment received an SMS. Within the same waiting-time group, SMS recipients miss less (for example 15-30 days: 29.8% vs 36.9%).

<img src="outputs/figures/10_sms_within_lead_group.png" alt="SMS and no-show within waiting-time groups" width="680">

> **So what:** do not conclude that SMS works. The clinic chose who got one. Randomly send SMS to half of the long-wait patients for a few weeks; only that tests it.

## The same analysis in Excel

I also built the analysis in Excel: a cleaned data table, a formula-based summary (COUNTIFS and AVERAGEIFS) that matches the Python results, PivotTables, combo charts, and slicers for gender, SMS and scholarship. The workbook is in [`excel/healthcare_no_show_analysis.xlsx`](excel/healthcare_no_show_analysis.xlsx). It contains the cleaned data (110,516 rows), so the same licence applies as for the original dataset (CC BY-NC-SA 4.0, see credit below).

<img src="docs/dashboard_excel.png" alt="Excel dashboard with PivotCharts and slicers" width="760">

> **So what:** the slicers make the SMS pattern easy to check. Filter `sms_received` to 1 and the same-day group disappears, because no same-day appointment received an SMS. That is why the raw SMS comparison is misleading.

## What a clinic should test next

1. A reminder or confirmation call for appointments booked 8+ days ahead.
2. A randomised SMS pilot: 22,707 appointments booked 4+ days ahead had no SMS and a 33.3% no-show rate (27.7% with SMS).
3. Offering earlier slots where possible, with caution: same-day patients may simply be the ones already planning to come.

Gender and weekday showed little or no effect, so they are poor places to spend effort.

## Method, and what this does not claim

- **Cleaning:** 11 of 110,527 rows removed (visit before booking, impossible ages), each step logged in [`docs/cleaning_log.md`](docs/cleaning_log.md). IDs kept as text.
- **Rates:** no-show rate per group with Wilson 95% confidence intervals.
- **Adjustment:** logistic regression of no-show on waiting-time group, age, scholarship, hypertension, diabetes, alcoholism, handicap, SMS and gender, with standard errors **clustered by patient**, because 66% of appointments belong to returning patients and are not independent. After adjustment, waiting time stays the strongest factor (odds about 6.8 times higher at 1-3 days and 12.8 times higher at 31+ days than same day); SMS 0.77, scholarship 1.30.
- **Not claimed:** causation (these are associations); that SMS reduces no-shows; any predictive accuracy (the model explains, it is not validated for prediction).

## Limits

About six weeks of appointment dates (29 Apr - 8 Jun 2016), one system, no reason recorded for missing a visit (distance, transport, illness), and Saturday has only 39 appointments.

<details>
<summary>Repository guide and how to run it</summary>

```
notebooks/01_data_cleaning.ipynb            cleaning with a logged reason for every change
notebooks/02_trends_and_patterns.ipynb      weekday, age, waiting time, gender, neighbourhood
notebooks/03_no_show_factors.ipynb          SMS paradox, logistic regression
notebooks/04_summary_and_recommendations.ipynb   summary tables and recommendations
app/dashboard.py                            Streamlit dashboard (reads only summary tables)
outputs/tables, outputs/figures             aggregated tables and charts
excel/                                      Excel workbook (cleaned data, PivotTables, dashboard)
docs/                                       cleaning log, key findings
```

Download the data from [Kaggle (Medical Appointment No Shows)](https://www.kaggle.com/datasets/joniarroba/noshowappointments), save it as `data/raw/KaggleV2-May-2016.csv`, then run the notebooks in order and `streamlit run app/dashboard.py`. 

```bash
git clone https://github.com/Bilaldataorbit/healthcare-appointments-analysis.git
pip install -r requirements.txt
```

Tools: Python (pandas, SciPy, statsmodels, matplotlib, Plotly, Streamlit), Excel.

</details>

**Data:** Kaggle "Medical Appointment No Shows" (`KaggleV2-May-2016.csv`), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The raw data is not included here. Portfolio and learning use, non-commercial.

**Author:** Bilal Raza · [GitHub](https://github.com/Bilaldataorbit)
 