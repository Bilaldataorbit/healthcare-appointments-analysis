# Cleaning log

Produced by `notebooks/01_data_cleaning.ipynb`. Data: Medical Appointment No Shows (Joni Hoppen, Kaggle, CC BY-NC-SA 4.0).

| Step | Issue found | Action | Rows before | Rows after | Rows affected |
|---|---|---|---|---|---|
| 1 | Misspelled or awkward column names (Hipertension, Handcap, No-show) | Renamed all 14 columns to lower case with underscores, spelling fixed | 110,527 | 110,527 | 0 |
| 2 | PatientId stored as a decimal number (large IDs shown as 2.98E+13); a few IDs written in scientific notation | Read as text so IDs stay exact; oddly written IDs kept as labels and counted | 110,527 | 110,527 | 5 |
| 3 | ScheduledDay and AppointmentDay are text; AppointmentDay never holds a time of day | Converted to dates (scheduled_at with time, scheduled_date, appointment_date); time zone ignored | 110,527 | 110,527 | 110,527 |
| 4 | Visit date earlier than the booking date | Dropped these rows: the two dates contradict each other and the true one is unknown | 110,527 | 110,522 | 5 |
| 5 | Negative age (-1) | Dropped the row: an age cannot be negative | 110,522 | 110,521 | 1 |
| 6 | Ages above 110 (115 on rows of two patients) | Dropped these rows: treated as entry errors (limit of 110 is a judgement call; age 102 is kept) | 110,521 | 110,516 | 5 |
| 7 | "No-show" holds Yes/No where Yes means the patient did NOT come | Recoded to no_show: 1 = missed the appointment, 0 = came | 110,516 | 110,516 | 110,516 |
| 8 | Handicap holds values 0 to 4 instead of 0/1 and its meaning is not documented | Kept the original values and added has_handicap (1 if above 0) | 110,516 | 110,516 | 2,235 |

## Checks that found nothing to fix

- No missing values anywhere in the file.
- No fully duplicated rows and no repeated AppointmentID.
- Gender holds only F and M.
- The 81 neighbourhood names are written consistently.

## Result

- Raw file: 110,527 rows. Clean file: 110,516 rows (11 removed).
- Clean file: 19 columns, saved as `data/processed/appointments_clean.csv` (not stored in the repo; run this notebook to create it).
