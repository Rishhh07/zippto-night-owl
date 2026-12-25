import duckdb
db=duckdb.connect()
db.execute(open('clean.sql').read())
for q in open('queries.sql').read().split(';'):
    if q.strip(): print(q.strip().split('\n')[0]); print(db.sql(q).df().to_string(index=False))
# small extract for the dashboard
db.sql("""SELECT city_clean city, store_id, date_trunc('week',ist)::date AS week, hour(ist) AS hour, night, launched,
 count(*) orders, sum(gmv) gmv, sum(refund) refunds, sum((delivered_minutes<=promised_minutes)::int) ontime,
 sum(revenue-rider-7) margin FROM orders_f GROUP BY ALL""").df().to_csv('data/summary.csv',index=False)
print(db.sql("SELECT max(ist), count(*) FILTER (ist>='2026-11-23'), count(*) FILTER (night AND launched AND store_id IN (SELECT store_id FROM read_csv('data/stores.csv') WHERE NOT night_enabled)) FROM orders_f"))
db.sql(open('queries.sql').read().split(';')[-2]).df().to_csv('data/experiment.csv',index=False)
