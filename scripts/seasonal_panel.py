import pandas as pd
from pathlib import Path

keys = ['district','crop','year','season']
aliases = {'ANUPUR':'ANUPPUR','BADWANI':'BARWANI','SHEHDOL':'SHAHDOL',
           'SINGROLI':'SINGRAULI','UMARIYA':'UMARIA'}
c = pd.read_csv('data/processed/district_yields.csv')
assert not c.duplicated(keys).any()
assert (c.area_ha>0).all() and (c.production_t.dropna()>0).all()
assert ((c.production_t/c.area_ha*1000-c.yield_kg_ha).abs().dropna()<1e-6).all()
assert c.season.eq('Whole Year').equals(c.year.eq(2009))
c[c.season.eq('Whole Year')].to_csv('data/processed/annual_2009.csv',index=False)
c = c[c.season.ne('Whole Year')].copy()
assert c.season.eq(c.crop.map({'Soyabean':'Kharif','Wheat':'Rabi'})).all()

w = pd.read_csv('data/processed/mp_weather.csv',parse_dates=['date'])
assert not w.duplicated(['district','date']).any()
assert w[['T2M_MAX','T2M_MIN','PRECTOTCORR']].notna().all().all()
assert (w.T2M_MAX>=w.T2M_MIN).all() and (w.PRECTOTCORR>=0).all()
m = pd.read_csv('data/processed/mp_mandi.csv',parse_dates=['date'])
m = m[m.crop.isin(c.crop.unique())].copy()
print('market input',len(m),'invalid',(~m.valid_price).sum())
m = m[m.valid_price].copy()
m.district = m.district.str.strip().str.upper().replace(aliases)
m.market = m.market.str.strip().str.upper()
m.variety = m.variety.str.strip().str.upper()
assert set(m.district)<=set(w.district)
assert m.date.notna().all() and (m.min_rs_q>0).all()
assert (m.min_rs_q<=m.modal_rs_q).all() and (m.modal_rs_q<=m.max_rs_q).all()
print('duplicates',m.duplicated().sum())
m = m.drop_duplicates()
print('clean',len(m))

def season_rows(data,crop):
    month = data.date.dt.month
    wheat = crop=='Wheat'
    window = (month>=10)|(month<=3) if wheat else month.between(6,10)
    part = data.loc[window].copy()
    part['year'] = part.date.dt.year - (part.date.dt.month<=3).astype(int) if wheat else part.date.dt.year
    part['season'] = 'Rabi' if wheat else 'Kharif'
    part['crop'] = crop
    return part

weather = pd.concat([season_rows(w,crop) for crop in c.crop.unique()])
weather['dry_day'] = weather.PRECTOTCORR<1
weather['hot_day'] = weather.T2M_MAX>=35
climate = weather.groupby(keys).agg(
    start=('date','min'),end=('date','max'),weather_days=('date','size'),
    rain_mm=('PRECTOTCORR','sum'),dry_days_lt_1mm=('dry_day','sum'),
    mean_max_c=('T2M_MAX','mean'),mean_min_c=('T2M_MIN','mean'),
    peak_max_c=('T2M_MAX','max'),days_ge_35c=('hot_day','sum')).reset_index()
market = pd.concat([season_rows(m[m.crop.eq(crop)],crop) for crop in c.crop.unique()])
daily = market.groupby(keys+['date','market'],as_index=False).modal_rs_q.median()
daily = daily.groupby(keys+['date'],as_index=False).modal_rs_q.median()
prices = daily.groupby(keys).agg(price_days=('date','size'),first_quote=('date','min'),
    last_quote=('date','max'),median_rs_q=('modal_rs_q','median'),
    p25_rs_q=('modal_rs_q',lambda x:x.quantile(.25)),
    p75_rs_q=('modal_rs_q',lambda x:x.quantile(.75))).reset_index()
prices = prices.merge(market.groupby(keys).agg(markets=('market','nunique'),
    quote_rows=('date','size')).reset_index(),on=keys,validate='1:1')
out = c.merge(climate,on=keys,how='left',validate='1:1').merge(prices,on=keys,how='left',validate='1:1')
assert len(out)==len(c) and out.weather_days.notna().all()
assert out.weather_days.eq((out.end-out.start).dt.days+1).all()
assert out.start.dt.month.eq(out.crop.map({'Wheat':10,'Soyabean':6})).all()
assert out.end.dt.month.eq(out.crop.map({'Wheat':3,'Soyabean':10})).all()
assert out.end.dt.year.eq(out.year+out.crop.eq('Wheat').astype(int)).all()
out['price_status']='available'
out.loc[out.median_rs_q.isna(),'price_status']='no_quotes'
out.loc[out.end<m.date.min(),'price_status']='before_archive'
out.loc[out.start<m.date.min(),'price_status']='before_archive'
out.loc[(out.start<m.date.min())&(out.end>=m.date.min()),'price_status']='partial_archive'
out['price_coverage_pct']=100*out.price_days.fillna(0)/out.weather_days
out = out.sort_values(keys)
out.to_csv('data/processed/mp_seasons.csv',index=False,float_format='%.6f')
joined = out[out.price_status.eq('available')&out.yield_kg_ha.notna()]
joined.to_csv('data/processed/mp_complete.csv',index=False,float_format='%.6f')
print(out.groupby(['crop','price_status']).size())
print(joined.groupby('crop').agg({'district':'nunique','year':['min','max','size'],'price_days':['min','median']}))
print(out.query("district=='INDORE' and year==2013")[['crop','start','end','rain_mm','yield_kg_ha','median_rs_q','price_days']].to_string(index=False))
print(out[out.price_status.eq('no_quotes')].groupby('crop').district.unique())
print(pd.read_csv('data/processed/mp_seasons.csv').shape)
