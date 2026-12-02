# Medical Appointment No-Shows: Data Cleaning and Trend Analysis

Why do patients miss their medical appointments? This project cleans a real public healthcare dataset and looks for patterns in who misses appointments and when, using Python (pandas, statsmodels) and a Streamlit dashboard.

**Live dashboard:** [healthcare-appointments-analysis on Streamlit Cloud](https://healthcare-appointments-analysis-ncq6hvzewgdys9yhnryv57.streamlit.app/)

**Main finding:** waiting time is the strongest pattern. Same-day appointments are missed 4.6% of the time; appointments booked 8 or more days ahead are missed 32.1% of the time, and they produce 57.1% of all no-shows.

## Question

Which appointment and patient characteristics are associated with a patient not showing up, and what could a clinic test to reduce no-shows?

## Data

- Source: Kaggle, "Medical Appointment No Shows" (file `KaggleV2-May-2016.csv`), licence [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- 110,527 appointments, 14 columns, 62,299 patients, appointments from 29 Apr to 8 Jun 2016, one system in Brazil.
- After cleaning: 110,516 appointments, 62,296 patients, no-show rate 20.2%.
- The raw data is **not included** in this repository (licence). Download it from Kaggle and save it as `data/raw/KaggleV2-May-2016.csv`.

## Project structure

```
notebooks/
  01_data_cleaning.ipynb           cleaning steps with a logged reason for every change
  02_trends_and_patterns.ipynb     no-show by weekday, age, waiting time, gender, neighbourhood
  03_no_show_factors.ipynb         scholarship, chronic conditions, SMS paradox, logistic regression
  04_summary_and_recommendations.ipynb   summary tables, recommendations, findings
app/dashboard.py                   Streamlit dashboard (reads only summary tables)
scripts/keepalive.py               keeps the live dashboard awake (used by a scheduled GitHub Action)
outputs/tables/                    aggregated CSV tables used by the dashboard
outputs/figures/                   charts
docs/                              cleaning log and key findings
```

## Data cleaning (11 of 110,527 rows removed)

Every step is recorded with the rows before, rows after and rows affected (`docs/cleaning_log.md`). In short:

- Columns renamed to snake_case and misspellings fixed (`Hipertension`, `Handcap`).
- `PatientId` read as text (5 IDs are written in scientific notation).
- Dates converted to real dates.
- 5 rows removed where the visit date is before the booking date.
- 1 row with age -1 and 5 rows with age above 110 removed (the 110 limit is a judgement call).
- `No-show` ("Yes"/"No") recoded so that 1 means the patient missed the appointment.

## Key findings

1. **Waiting time is the strongest pattern.** No-show rises from 4.6% (same day) to 33.0% (31+ days). After adjusting for the other factors, the odds of a no-show are about 6.8 times higher at 1-3 days and about 12.8 times higher at 31+ days than for same-day appointments.
2. **Age:** ages 5-34 miss more (about 24%); ages 50+ miss less (15-17%).
3. **SMS paradox:** patients who received an SMS missed more (27.6% vs 16.7%), but no same-day appointment received an SMS. Within the same waiting-time group, SMS recipients missed less (for example 15-30 days: 29.8% vs 36.9%). This is an association, not proof that SMS works, because the clinic chose who got an SMS.
4. **Little or no effect:** gender and weekday (Saturday has only 39 appointments).
5. **Adjusted odds ratios** (logistic regression, cluster-robust by patient): scholarship 1.30, SMS 0.77, alcoholism 1.39 (small group).

### Ideas a clinic could test

- Focus reminders on appointments booked 8+ days ahead.
- Pilot a reminder for appointments booked 4+ days ahead that received no SMS (33.3% no-show vs 27.7% with SMS).
- Randomly send SMS to half of the patients to measure its real effect.

## Key charts

**Waiting time is the strongest pattern.** No-show rate rises from 4.6% on the same day to 33.0% at 31+ days (bars show 95% confidence intervals).

<img src="outputs/figures/06_no_show_by_lead_time.png" alt="No-show rate by waiting time" width="720">

**8+ day bookings are 36% of appointments but 57% of all no-shows.**

<img src="outputs/figures/12_share_of_noshows_by_lead.png" alt="Share of appointments and no-shows by waiting time" width="720">

**Age and waiting time together.** The highest risk is ages 5-34 booked 15+ days ahead (36-41%).

<img src="outputs/figures/13_risk_heatmap.png" alt="No-show rate heatmap by age group and waiting time" width="720">

**The SMS paradox.** Raw SMS recipients miss more, but within the same waiting-time group they miss less.

<img src="outputs/figures/10_sms_within_lead_group.png" alt="SMS and no-show within waiting-time groups" width="720">

**Adjusted odds ratios** (1 = no effect). Waiting-time groups are shown in the notebook and dashboard.

<img src="outputs/figures/11_adjusted_odds_ratios.png" alt="Adjusted odds ratios" width="720">

## Limitations

- Only about 6 weeks of appointment dates, from one system in Brazil.
- 66% of appointments belong to patients who appear more than once, so rows are not fully independent.
- The data has no reason for missing an appointment (distance, transport, illness).
- All results are associations, not causes.

## Run it yourself

```bash
git clone https://github.com/Bilaldataorbit/healthcare-appointments-analysis.git
cd healthcare-appointments-analysis
pip install -r requirements.txt
```

Download the data from Kaggle and save it as `data/raw/KaggleV2-May-2016.csv`. Run the notebooks in order (01 to 04), then start the dashboard:

```bash
streamlit run app/dashboard.py
```

## Tools

Python (pandas, NumPy, SciPy, statsmodels, matplotlib, Plotly, Streamlit), Jupyter.

## Author

Bilal Raza · [GitHub](https://github.com/Bilaldataorbit)

Data credit: Kaggle "Medical Appointment No Shows", CC BY-NC-SA 4.0. This project is for learning and portfolio use (non-commercial) and is shared under the same licence for any derived material.
