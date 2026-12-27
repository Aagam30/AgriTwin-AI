import pandas as pd
import statsmodels.formula.api as sm
d=pd.read_csv('data/processed/mp_seasons.csv').query("crop=='Wheat'").copy()
d['rain100']=d.rain_mm/100
d['heat10']=d.days_ge_35c/10
r=[]
for yr in sorted(d.year.unique()):
    g=d[d.year!=yr]
    fit=sm.ols('yield_kg_ha ~ rain100 + heat10 + C(district) + C(year)',g).fit(cov_type='cluster',cov_kwds={'groups':g.district},use_t=True)
    r.append([yr,fit.params.heat10,fit.pvalues.heat10])
a=pd.DataFrame(r,columns=['excluded_year','heat10','p'])
a.to_csv('reports/metrics/wheat_sensitivity.csv',index=False)
print(a.describe())
from PIL import Image
for f in ['mandi_trends','weather_yield','yield_distribution']:
    print(f,Image.open(f+'.png').size)
