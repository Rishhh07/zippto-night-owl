-- Q1
SELECT count(*) FROM orders_f;
-- Q2
SELECT city_clean, round(sum(gmv-refund),2) net_gmv FROM orders_f WHERE launched GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100*avg(night::int),2) FROM orders_f WHERE launched;
-- Q4, Q5, Q9
SELECT night, count(*) orders, round(avg(gmv),2) aov, round(100*avg((delivered_minutes<=promised_minutes)::int),2) ontime_pct,
 round(100*sum(refund)/sum(gmv),2) refund_pct FROM orders_f WHERE launched GROUP BY 1 ORDER BY 1;
-- Q6 (store cost = 2300 x night-enabled stores x nights since launch, so empty store-nights count)
WITH s AS (SELECT 2300.0*(SELECT count(*) FROM read_csv('data/stores.csv') WHERE night_enabled)
 *(SELECT count(DISTINCT ist::date) FROM orders_f WHERE launched) AS cost)
SELECT night, round((sum(revenue-rider-7) - CASE WHEN night THEN max(s.cost) ELSE 0 END)/count(*),2) cm,
 round((sum(revenue-rider-7-0.22*refund) - CASE WHEN night THEN max(s.cost) ELSE 0 END)/count(*),2) cm_if_refunds_deducted
FROM orders_f, s WHERE launched GROUP BY night ORDER BY night;
-- Q7
WITH n AS (SELECT count(DISTINCT ist::date) n FROM orders_f WHERE launched),
s AS (SELECT city AS c, count(*)*2300.0*max(n) cost FROM read_csv('data/stores.csv'), n WHERE night_enabled GROUP BY 1)
SELECT city_clean, round((sum(revenue-rider-7)-max(cost))/count(*),2) cm, count(*) FROM orders_f JOIN s ON c=city_clean
WHERE launched AND night GROUP BY 1 ORDER BY 2;
-- Q8
SELECT round(100*avg((n>=2)::int),2), count(*) FROM (SELECT customer_id,count(*) n FROM orders_f WHERE launched AND night GROUP BY 1);
-- Q10 (test orders excluded first)
SELECT (SELECT count(*) FROM read_csv('data/orders.csv') WHERE NOT is_test)-(SELECT count(*) FROM clean);
-- Q11
SELECT count(*) FROM read_csv('data/orders.csv', types={'created_at':'VARCHAR'}) WHERE created_at LIKE '%Z';
-- Q12 and experiment economics (per assigned user, since launch)
SELECT a.experiment_group, count(DISTINCT a.customer_id) users,
 count(o.order_id) FILTER (night)/count(DISTINCT a.customer_id) night_per_user,
 count(o.order_id) FILTER (NOT night)/count(DISTINCT a.customer_id) day_per_user,
 sum(revenue-rider-7)/count(DISTINCT a.customer_id) cm_before_store_per_user
FROM read_csv('data/experiment_assignment.csv') a
LEFT JOIN orders_f o ON o.customer_id=a.customer_id AND launched GROUP BY 1 ORDER BY 1;
