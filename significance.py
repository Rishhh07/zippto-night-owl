import duckdb
from scipy import stats
db = duckdb.connect()
db.execute(open('clean.sql').read())
u = db.sql("""SELECT a.experiment_group g,
 count(o.order_id) FILTER (launched AND night) night_orders,
 coalesce(sum(revenue-rider-7) FILTER (launched),0) margin,
 count(o.order_id) FILTER (NOT launched) pre_orders
FROM read_csv('data/experiment_assignment.csv') a LEFT JOIN orders_f o USING(customer_id)
GROUP BY a.customer_id, g""").df()
f, c = u[u.g=='free_delivery'], u[u.g=='control']
for m in ['night_orders','margin','pre_orders']:
    r = stats.ttest_ind(f[m], c[m], equal_var=False)
    ci = r.confidence_interval()
    print(f"{m}: difference {f[m].mean()-c[m].mean():.3f}, 95% CI {ci.low:.3f} to {ci.high:.3f}, p={r.pvalue:.4g}")
