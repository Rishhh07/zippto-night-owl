# Appendix

## M1 Data quality

|Issue|Raw rows affected|Fix|
|---|---|---|
|Test orders|917|Removed|
|Duplicate rows (after test removal)|3685|Kept one per order_id and status|
|UTC timestamps|102224|Added 5:30|
|Non-standard city spellings|102359|Mapped to 4 cities|
|Refunds as negative rows|10128|Linked by order_id without -R|
|Cancelled rows|8793|Excluded from answers|

Rows before cleaning: 340,249. After: 335,647. Delivered: 316,981.

## M2 Contribution margin per order since launch, after store cost (Rs)

|band|Bengaluru|Gurugram|Hyderabad|Mumbai|
|---|---|---|---|---|
|00-04|-1.77|-50.65|-52.14|-9.41|
|04-08|100.88|95.82|99.9|96.56|
|08-12|97.19|98.52|96.47|97.8|
|12-16|99.62|98.96|98.05|98.52|
|16-20|96.97|98.29|97.89|97.32|
|20-24|94.44|95.43|95.72|95.52|

## M4a Randomisation check (before launch)

|Metric|Free|Control|Difference|95% CI|p|
|---|---|---|---|---|---|
|Pre-launch orders per user|3.408|3.414|-0.007|-0.065 to 0.052|0.826|
|Pre-launch spend per user|1961.779|1972.911|-11.131|-46.188 to 23.926|0.534|
|Pre-launch AOV|575.664|578.492|-2.828|-6.524 to 0.867|0.134|

Group sizes: {'free_delivery': 21098, 'control': 20902}. Sample ratio test p = 0.341.

## M4b Effects since launch (per assigned user)

|Metric|Free|Control|Difference|95% CI|p|
|---|---|---|---|---|---|
|Night conversion (%)|21.528|21.175|0.353|-0.431 to 1.137|0.377|
|Night orders|0.747|0.65|0.097|0.067 to 0.126|1.66e-10|
|Night AOV (buyers)|473.893|474.338|-0.445|-6.448 to 5.558|0.884|
|Night margin before store cost|27.821|40.298|-12.477|-14.155 to -10.799|5.5e-48|
|All-day margin before store cost|364.371|371.836|-7.465|-13.772 to -1.158|0.0204|
|Day orders|3.454|3.421|0.033|-0.026 to 0.091|0.275|

## M4c Novelty check: night orders per user by week

|Week|Free|Control|Difference|95% CI|Lift|
|---|---|---|---|---|---|
|2026-09-28|0.108|0.079|0.029|0.022 to 0.036|36.7%|
|2026-10-05|0.1|0.079|0.021|0.015 to 0.028|26.6%|
|2026-10-12|0.095|0.085|0.01|0.004 to 0.017|11.8%|
|2026-10-19|0.09|0.079|0.011|0.005 to 0.018|13.9%|
|2026-10-26|0.088|0.08|0.008|0.002 to 0.014|10.0%|
|2026-11-02|0.092|0.081|0.01|0.004 to 0.017|13.6%|
|2026-11-09|0.088|0.082|0.006|-0.000 to 0.013|7.3%|
|2026-11-16|0.084|0.084|-0.0|-0.006 to 0.006|0.0%|

## Bonus: day orders per customer per week (self-selected groups, not causal)

|night_user|before|after|change|
|---|---|---|---|
|False|0.447|0.452|0.005|
|True|0.432|0.43|-0.002|

## Bonus: night order forecast

|week_from|orders|
|---|---|
|2026-11-23|3439|
|2026-11-30|3388|
|2026-12-07|3337|
|2026-12-14|3286|

Backtest error on the last 14 days (MAPE): 4.4%.