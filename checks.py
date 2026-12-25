import os, duckdb, pandas as pd
from scipy import stats
db = duckdb.connect(); db.execute(open('clean.sql').read())
x = db.sql("select night, count(*) n, avg(gmv) gmv, avg(discount) discount, avg(delivery_fee) fee, avg(revenue) revenue, avg(rider) rider from orders_f where launched group by 1 order by 1 desc").df()
x['store_cost'] = [2300*16*56/x.n[0], 0]
x['margin'] = x.revenue - x.rider - 7 - x.store_cost
print(x.round(2).T)
p = 'data/customers.csv' if os.path.exists('data/customers.csv') else 'customers.csv'
a = pd.read_csv('data/experiment_assignment.csv').merge(pd.read_csv(p), on='customer_id')
print('City balance p =', round(stats.chi2_contingency(pd.crosstab(a.city, a.experiment_group))[1], 2))
