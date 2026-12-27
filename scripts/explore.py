import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import statsmodels.formula.api as sm
from pathlib import Path

data=pd.read_csv('data/processed/mp_seasons.csv')
assert not data.duplicated(['district','year','crop']).any()
crops=['Soyabean','Wheat']
colors=['#087461','#b66b10']
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,
                     'grid.alpha':.18,'axes.axisbelow':True,'font.size':11})
def save(fig,name,title,footer):
    fig.suptitle(title,fontsize=18,fontweight='bold',y=.98)
    fig.text(.5,.018,footer,ha='center',fontsize=10,color='#40515c')
    fig.tight_layout(rect=[.02,.06,.98,.91])
    fig.savefig('reports/figures/'+name+'.png',dpi=170)
    plt.close(fig)

fig,axes=plt.subplots(1,2,figsize=(11,5))
weather,axw=plt.subplots(2,2,figsize=(11,8))
prices,axp=plt.subplots(1,2,figsize=(11,5))
stats=[]
trends=[]
for i,crop in enumerate(crops):
    d=data.query('crop==@crop').dropna(subset=['yield_kg_ha']).copy()
    d['rain100']=d.rain_mm/100
    d['heat10']=d.days_ge_35c/10
    print(crop,len(d),d.district.nunique(),d.year.nunique())
    ax=axes[i]
    ax.hist(d.yield_kg_ha,bins=25,color=colors[i],alpha=.83)
    med=d.yield_kg_ha.median()
    ax.axvline(med,color='#172738',ls='--',label=f'Median {med:,.0f} kg/ha')
    ax.set(title=crop,xlabel='Yield (kg/ha)',ylabel='District-seasons')
    ax.legend(frameon=False)
    model=sm.ols('yield_kg_ha ~ rain100 + heat10 + C(district) + C(year)',data=d).fit(
        cov_type='cluster',cov_kwds={'groups':d.district},use_t=True)
    for j,(term,label) in enumerate([('rain100','Rainfall (100 mm)'),('heat10','Hot days (10 days)')]):
        other='heat10' if j==0 else 'rain100'
        controls=f' ~ {other} + C(district) + C(year)'
        x=sm.ols(term+controls,data=d).fit().resid
        y=sm.ols('yield_kg_ha'+controls,data=d).fit().resid
        slope=model.params[term]
        lo,hi=model.conf_int().loc[term]
        raw=d[term].corr(d.yield_kg_ha,method='spearman')
        stats.append(dict(crop=crop,variable=term,n=len(d),spearman=raw,estimate=slope,low=lo,high=hi,p=model.pvalues[term]))
        ax=axw[i,j]
        ax.scatter(x,y,s=11,alpha=.28,color=colors[i],edgecolors='none')
        span=np.array([x.min(),x.max()])
        ax.plot(span,span*slope,color='#172738',lw=2)
        ax.set(title=f'{crop}  |  {slope:+.0f} kg/ha  (95% CI {lo:+.0f} to {hi:+.0f})',
               xlabel='Adjusted '+label,ylabel='Adjusted yield (kg/ha)')
    for cutoff in [1,30,60]:
        p=d.query("price_status=='available' and price_days>=@cutoff")
        years=sorted(p.year.unique())
        assert years==[2008,2010,2011,2012,2013]
        balanced=p.groupby('district').filter(lambda g:len(g)==len(years))
        series=balanced.groupby('year').median_rs_q.median()
        for yr,val in series.items():
            trends.append(dict(crop=crop,minimum_days=cutoff,year=yr,districts=balanced.district.nunique(),median_rs_q=val))
        if cutoff==30:
            ax=axp[i]
            for _,g in balanced.groupby('district'):
                ax.plot(g.year,g.median_rs_q,alpha=.15,color=colors[i])
            ax.plot(series.index,series.values,'o-',lw=3,color=colors[i])
            ax.set(title=f'{crop}  |  {balanced.district.nunique()} districts',ylabel='INR per quintal',xlabel='Crop year',xticks=years)
            for yr,val in series.items():
                ax.annotate(f'{val:,.0f}',(yr,val),xytext=(0,9),textcoords='offset points',ha='center',fontsize=9)
            print(series.to_dict())
save(fig,'yield_distribution','MP crop yields, 1997ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œ2013','Seasonal records with known yield. The 2009 records have annual labels and are excluded.')
save(weather,'weather_yield','Weather and yield within districts','Each axis removes district, year and the other weather variable. Hot days have a maximum of at least 35ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â°C. Intervals clustered by district.')
save(prices,'mandi_trends','Seasonal mandi prices in Madhya Pradesh','Bold line shows the median across the same districts each year. Thin lines show districts. Minimum 30 quoted days per season. No 2009 seasonal label.')
s=pd.DataFrame(stats)
t=pd.DataFrame(trends)
s.to_csv('reports/metrics/weather_stats.csv',index=False)
t.to_csv('reports/metrics/price_trends.csv',index=False)
print(s.to_string(index=False))
print(t.groupby(['crop','minimum_days']).median_rs_q.agg(lambda x:100*(x.iloc[-1]/x.iloc[0]-1)))
