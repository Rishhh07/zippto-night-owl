-- Legacy POS stamps are UTC (end in Z): add 5:30. App stamps are already IST.
CREATE OR REPLACE TABLE clean AS
WITH t AS (
 SELECT *, CASE WHEN created_at LIKE '%Z'
   THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL '330 minutes'
   ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS ist,
  CASE WHEN lower(trim(city)) IN ('mumbai','bombay') THEN 'Mumbai'
       WHEN lower(trim(city)) IN ('bengaluru','bangalore','blr') THEN 'Bengaluru'
       WHEN lower(trim(city)) IN ('gurugram','gurgaon') THEN 'Gurugram'
       WHEN lower(trim(city)) IN ('hyderabad','hyd') THEN 'Hyderabad' END AS city_clean
 FROM read_csv('data/orders.csv', types={'created_at':'VARCHAR'})
 WHERE NOT is_test)
SELECT * FROM t QUALIFY row_number() OVER (PARTITION BY order_id,status ORDER BY source_system)=1;

CREATE OR REPLACE TABLE orders_f AS
SELECT d.*, coalesce(r.refund,0) AS refund, hour(ist)<4 AS night,
 ist>=TIMESTAMP '2026-09-28' AS launched,
 0.22*(gmv-discount)+delivery_fee AS revenue, c.rider_cost_per_order AS rider, e.experiment_group AS grp
FROM clean d
LEFT JOIN (SELECT replace(order_id,'-R','') AS order_id, -sum(gmv) refund FROM clean WHERE status='REFUNDED' GROUP BY 1) r USING(order_id)
JOIN read_csv('data/cost_rider_by_hour.csv') c ON c.hour=hour(d.ist)
LEFT JOIN read_csv('data/experiment_assignment.csv') e USING(customer_id)
WHERE d.status='DELIVERED';
