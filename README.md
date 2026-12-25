# Zippto Night Owl
Run: put `orders.csv` in `data/`, then `python run.py` and `streamlit run app.py`.
Files: `clean.sql` (cleaning), `queries.sql` (12 answers), `app.py` (dashboard), `report.md` (CFO memo).

## Cleaning
- Test orders removed; city spellings mapped to 4 names.
- `Z` timestamps (102,224 raw rows) converted from UTC to IST.
- 3,685 duplicate rows removed (same order_id and status, test rows excluded first).
- Refund ids end in `-R`; linked back to the original order.

## Answers
| # | Answer | Query |
|---|---|---|
| 1 | 316,981 | Q1 |
| 2 | Bengaluru ₹32,123,771.74, Mumbai ₹29,164,027.49, Gurugram ₹17,017,372.66, Hyderabad ₹16,815,852.52 | Q2 |
| 3 | 16.89% | Q3 |
| 4 | Night ₹475.08, day ₹575.30 | Q4 |
| 5 | Night 80.31%, day 66.58% | Q5 |
| 6 | Night −₹21.52, day ₹97.17 | Q6 |
| 7 | Hyderabad (−₹52.14) | Q7 |
| 8 | 85.72% | Q8 |
| 9 | Night 2.72%, day 1.81% | Q9 |
| 10 | 3,685 | Q10 |
| 11 | 102,224 | Q11 |
| 12 | Free 0.747, control 0.650, lift 14.86% | Q12 |
