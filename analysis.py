import duckdb, numpy as np, pandas as pd
from scipy import stats
db = duckdb.connect(); db.execute(open('clean.sql').read())
q = lambda s: db.sql(s).df()
o = q("SELECT order_id,customer_id,store_id,city_clean city,ist,night,launched,grp,gmv,refund,revenue,rider,delivered_minutes<=promised_minutes ontime FROM orders_f")
o['week'] = o.ist.dt.to_period('W').dt.start_time
o['hour'] = o.ist.dt.hour
# store-night cost, shared over that store-week's night orders (empty nights included)
m = o.night & o.launched
size = o[m].groupby(['store_id','week'])['order_id'].transform('size')
o['store_cost'] = 0.0
o.loc[m,'store_cost'] = 2300*7/size
o['cm_pre'] = o.revenue - o.rider - 7
o['cm'] = o.cm_pre - o.store_cost
o['band'] = pd.cut(o.hour,[-1,3,7,11,15,19,23],labels=['00-04','04-08','08-12','12-16','16-20','20-24']).astype(str)
o[['customer_id','store_id','city','week','band','night','launched','grp','gmv','refund','cm','ontime']].to_parquet('data/orders_dash.parquet',index=False)
L = o[o.launched]
out = ['# Appendix']
def table(title, df): 
    out.append(f"\n## {title}\n\n|" + "|".join(map(str,df.columns)) + "|\n|" + "---|"*len(df.columns))
    out.extend("|" + "|".join(map(str,r)) + "|" for r in df.itertuples(index=False))

# M1 data quality
r = q("""SELECT count(*) total, count(*) FILTER (is_test) test, count(*) FILTER (created_at LIKE '%Z') utc,
 count(*) FILTER (city NOT IN ('Mumbai','Bengaluru','Gurugram','Hyderabad')) spell, count(*) FILTER (status='REFUNDED') refunds,
 count(*) FILTER (status='CANCELLED') cancelled FROM read_csv('data/orders.csv', types={'created_at':'VARCHAR'})""").iloc[0]
after = q("SELECT count(*) n FROM clean").n[0]
table('M1 Data quality', pd.DataFrame([
 ['Test orders',r.test,'Removed'],['Duplicate rows (after test removal)',r.total-r.test-after,'Kept one per order_id and status'],
 ['UTC timestamps',r.utc,'Added 5:30'],['Non-standard city spellings',r.spell,'Mapped to 4 cities'],
 ['Refunds as negative rows',r.refunds,'Linked by order_id without -R'],['Cancelled rows',r.cancelled,'Excluded from answers']],columns=['Issue','Raw rows affected','Fix']))
out.append(f"\nRows before cleaning: {r.total:,}. After: {after:,}. Delivered: {len(o):,}.")

# M2 margin by hour band and city
p = L.pivot_table(index='band',columns='city',values='cm',aggfunc='mean').round(2).reset_index()
table('M2 Contribution margin per order since launch, after store cost (Rs)', p)

# M4 experiment
a = pd.read_csv('data/experiment_assignment.csv')[['customer_id','experiment_group']]
def per_user(d):
    g = d.groupby('customer_id')
    return pd.DataFrame({'orders':g.size(),'gmv':g.gmv.sum(),'margin':g.cm_pre.sum()})
pre = a.join(per_user(o[~o.launched]),on='customer_id').fillna(0)
nt = a.join(per_user(L[L.night]),on='customer_id').fillna({'orders':0,'margin':0})
al = a.join(per_user(L),on='customer_id').fillna({'orders':0,'margin':0})
nt['converted'] = (nt.orders>0)*100.0
nt['aov'] = nt.gmv/nt.orders
def test(name, d, col):
    f = d[d.experiment_group=='free_delivery'][col].dropna(); c = d[d.experiment_group=='control'][col].dropna()
    t = stats.ttest_ind(f,c,equal_var=False); ci = t.confidence_interval()
    return [name, round(f.mean(),3), round(c.mean(),3), round(f.mean()-c.mean(),3), f"{ci.low:.3f} to {ci.high:.3f}", f"{t.pvalue:.3g}"]
cols = ['Metric','Free','Control','Difference','95% CI','p']
pre['gmv_per_order'] = pre.gmv/pre.orders.replace(0,np.nan)
bal = [test('Pre-launch orders per user',pre,'orders'), test('Pre-launch spend per user',pre,'gmv'), test('Pre-launch AOV',pre,'gmv_per_order')]
table('M4a Randomisation check (before launch)', pd.DataFrame(bal,columns=cols))
n = a.experiment_group.value_counts()
out.append(f"\nGroup sizes: {n.to_dict()}. Sample ratio test p = {stats.binomtest(int(n.iloc[0]),int(n.sum())).pvalue:.3g}.")
table('M4b Effects since launch (per assigned user)', pd.DataFrame([
 test('Night conversion (%)',nt,'converted'), test('Night orders',nt,'orders'), test('Night AOV (buyers)',nt,'aov'),
 test('Night margin before store cost',nt,'margin'), test('All-day margin before store cost',al,'margin'),
 test('Day orders',a.join(per_user(L[~L.night]),on='customer_id').fillna({'orders':0}),'orders')],columns=cols))
weekly = []
for w,d in L[L.night].groupby('week'):
    x = test(str(w.date()), a.join(d.groupby('customer_id').size().rename('k'),on='customer_id').fillna({'k':0}),'k')
    weekly.append(x[:5] + [f"{100*(x[1]/x[2]-1):.1f}%"])
table('M4c Novelty check: night orders per user by week', pd.DataFrame(weekly,columns=['Week','Free','Control','Difference','95% CI','Lift']))

# Bonus 1: did night users raise day orders? (change from before launch)
users = pd.DataFrame({'customer_id':o.customer_id.unique()})
users['night_user'] = users.customer_id.isin(L[L.night].customer_id)
users = users.join((o[~o.night].groupby(['customer_id','launched']).size().unstack(fill_value=0)/[8,8]).rename(columns={False:'before',True:'after'}),on='customer_id').fillna(0)
b = users.groupby('night_user')[['before','after']].mean(); b['change'] = b.after-b.before
table('Bonus: day orders per customer per week (self-selected groups, not causal)', b.round(3).reset_index())

# Bonus 2: 4-week night demand forecast (linear trend + weekday pattern)
s = L[L.night].groupby(L.ist.dt.normalize()).size()
def forecast(train, days):
    x = np.arange(len(train)); slope, base = np.polyfit(x, train.values, 1)
    ratio = (train/(base+slope*x)).groupby(train.index.dayofweek).mean()
    idx = pd.date_range(train.index[-1]+pd.Timedelta(days=1), periods=days)
    return pd.Series((base+slope*np.arange(len(train),len(train)+days))*ratio.reindex(idx.dayofweek).values, index=idx)
mape = 100*np.mean(np.abs(forecast(s[:-14],14).values/s[-14:].values-1))
f = forecast(s,28); f.rename('orders').rename_axis('date').reset_index().to_csv('data/forecast.csv',index=False)
table('Bonus: night order forecast', f.resample('7D').sum().round().astype(int).rename('orders').rename_axis('week_from').reset_index().assign(week_from=lambda d:d.week_from.dt.date))
out.append(f"\nBacktest error on the last 14 days (MAPE): {mape:.1f}%.")
open('results.md','w').write("\n".join(out))
print("\n".join(out)); print("CHECK night cm:", round(L[L.night].cm.mean(),2))
