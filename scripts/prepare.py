import pandas as pd, json
from pathlib import Path
c=pd.read_csv('data/raw/crops/crop.csv').query("State_Name=='Madhya Pradesh' and Crop in ['Wheat','Soyabean','Gram']").copy()
c.Season=c.Season.str.strip()
c=c[c.Season!='Whole Year'].copy()
c.columns=['state','district','year','season','crop','area_ha','production_t']
c['yield_t_ha']=c.production_t/c.area_ha.where(c.area_ha>0)
c.to_csv('data/processed/mp_yield.csv',index=False)
print(c.groupby('crop').yield_t_ha.agg(['count','min','max']),c.district.nunique(),c.yield_t_ha.isna().sum())
w=[]
for f in Path('data/raw/weather').glob('*.json'):
 j=json.loads(f.read_text())
 a=pd.DataFrame(j['properties']['parameter']).replace(-999,None)
 a.index=pd.to_datetime(a.index,format='%Y%m%d')
 a['district']=f.stem.upper()
 w.append(a)
weather=pd.concat(w)
weather.to_csv('data/processed/mp_weather.csv',index_label='date')
print(weather.shape,weather.isna().sum(),weather.index.min(),weather.index.max())
m=[]
for f in sorted(Path('data/raw/mandi').glob('*_20*.csv')):
 a=pd.read_csv(f,header=None,encoding='latin1',dtype=str)
 a=a[a[0]=='Madhya Pradesh'].copy()
 a.columns=['state','district','market','variety','group','arrivals_t','min_rs_q','max_rs_q','modal_rs_q','date']
 a['crop']=f.stem.split('_')[0]
 m.append(a)
p=pd.concat(m,ignore_index=True)
p.date=pd.to_datetime(p.date,format='%d %b %Y',errors='coerce')
for col in ['min_rs_q','max_rs_q','modal_rs_q','arrivals_t']:
 p[col]=pd.to_numeric(p[col],errors='coerce')
p['valid_price']=(p.min_rs_q>0)&(p.min_rs_q<=p.modal_rs_q)&(p.modal_rs_q<=p.max_rs_q)&p.date.notna()
print(p.groupby('crop').agg({'date':['min','max'],'market':'nunique','valid_price':['size','sum']}),p.duplicated().sum(),p.district.nunique())
p.to_csv('data/processed/mp_mandi.csv',index=False)
