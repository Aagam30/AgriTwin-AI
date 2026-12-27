from pathlib import Path
import pandas as pd
import json
points=pd.read_csv('data/processed/points.csv')
weather=[]
for district,lat,lon in points.values:
    raw=json.loads(Path('data/raw/weather',district.title()+'.json').read_text())
    assert raw['geometry']['coordinates'][:2]==[lon,lat]
    data=pd.DataFrame(raw['properties']['parameter']).replace(-999,float('nan'))
    data.index=pd.to_datetime(data.index,format='%Y%m%d')
    assert data.index.sort_values().equals(pd.date_range('1997-01-01','2017-12-31'))
    data['district']=district
    weather.append(data)
w=pd.concat(weather)
print(w.shape,w.isna().sum(),(w.T2M_MIN>w.T2M_MAX).sum(),(w.PRECTOTCORR<0).sum())
w.to_csv('data/processed/mp_weather.csv',index_label='date')
raw=pd.read_csv('data/raw/crops/crop.csv')
c=raw.query("State_Name=='Madhya Pradesh' and Crop in ['Soyabean','Wheat']").copy()
c.columns=['state','district','year','season','crop','area_ha','production_t']
c.season=c.season.str.strip()
c['yield_t_ha']=c.production_t/c.area_ha.where(c.area_ha>0)
c['yield_kg_ha']=1000*c.yield_t_ha
keys=['district','year','crop']
assert not c.duplicated(keys).any()
c.to_csv('data/processed/district_yields.csv',index=False)
grid=pd.MultiIndex.from_product([points.district,range(1997,2014),['Soyabean','Wheat']],names=keys).to_frame(index=False)
audit=grid.merge(c,how='left',on=keys)
span=raw.query("State_Name=='Madhya Pradesh'").groupby('District_Name').Crop_Year.agg(['min','max'])
audit=audit.join(span,on='district')
audit['status']='seasonal'
audit.loc[audit.season.isna(),'status']='missing_crop'
audit.loc[~audit.year.between(audit['min'],audit['max']),'status']='outside_district_span'
audit.loc[audit.season=='Whole Year','status']='annual_only'
audit.loc[audit.season.notna() & audit.yield_t_ha.isna(),'status']='missing_yield'
audit.to_csv('data/processed/mp_coverage.csv',index=False)
print(audit.groupby(['crop','status']).size())
print(audit.query("status=='missing_crop'")[keys].to_string(index=False))
print(c.groupby(['crop','season']).size())
