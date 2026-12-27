import pandas as pd
import numpy as np
from pathlib import Path

KEY=['district','crop','year']
TARGET='yield_kg_ha'
def longest(mask):
    runs=mask.ne(mask.shift()).cumsum()
    return int(mask.groupby(runs).sum().max())

def features(daily):
    rain=daily.PRECTOTCORR
    heat=daily.T2M_MAX
    dry=rain<1
    hot=heat>=35
    result={'rain_mm':rain.sum(),'rain_days':int((~dry).sum()),
            'max_rain_7d_mm':rain.rolling(7).sum().max(),
            'dry_days':int(dry.sum()),'longest_dry_days':longest(dry),
            'dry_spells_7d':int((dry.groupby(dry.ne(dry.shift()).cumsum()).sum()>=7).sum()),
            'hot_days':int(hot.sum()),'longest_hot_days':longest(hot),
            'heat_excess_c_days':(heat-35).clip(lower=0).sum(),
            'mean_max_c':heat.mean(),'mean_min_c':daily.T2M_MIN.mean()}
    for index,block in enumerate([daily.iloc[:30],daily.iloc[30:60],daily.iloc[60:90]],1):
        result[f'rain_block{index}_mm']=block.PRECTOTCORR.sum()
        result[f'hot_block{index}_days']=int((block.T2M_MAX>=35).sum())
    if len(daily)>90:
        late=daily.iloc[90:]
        result['rain_days91_150_mm']=late.PRECTOTCORR.sum()
        result['hot_days91_150']=int((late.T2M_MAX>=35).sum())
    return result

def build(late=False):
    crops=pd.read_csv('data/processed/mp_seasons.csv',usecols=KEY+['start','end',TARGET],parse_dates=['start','end'])
    if late:
        crops=crops[crops.crop=="Wheat"]
    weather=pd.read_csv('data/processed/mp_weather.csv',parse_dates=['date']).set_index(['district','date']).sort_index()
    assert weather.index.is_unique and not crops.duplicated(KEY).any()
    rows=[]
    for row in crops.itertuples(index=False):
        cutoff=row.start+pd.Timedelta(days=149 if late else 89)
        assert cutoff<row.end
        daily=weather.loc[row.district].loc[row.start:cutoff]
        assert daily.index.equals(pd.date_range(row.start,cutoff)) and daily.notna().all().all()
        values=features(daily)
        assert np.isclose(sum(values[f'rain_block{i}_mm'] for i in range(1,4)) + values.get("rain_days91_150_mm",0),values['rain_mm'])
        assert sum(values[f'hot_block{i}_days'] for i in range(1,4)) + values.get("hot_days91_150",0)==values['hot_days']
        rows.append(dict(district=row.district,crop=row.crop,year=row.year,cutoff=cutoff,**values))
    panel=pd.DataFrame(rows).merge(crops[KEY+[TARGET]],on=KEY,validate='1:1')
    history=crops.set_index(KEY)[TARGET]
    for lag in [2,3,4]:
        lookup=pd.MultiIndex.from_arrays([panel.district,panel.crop,panel.year-lag])
        panel[f'lag{lag}']=history.reindex(lookup).to_numpy()
    lag_cols=['lag2','lag3','lag4']
    panel['prior_yield_count']=panel[lag_cols].count(axis=1)
    panel['prior_yield_mean']=panel[lag_cols].mean(axis=1)
    panel['prior_yield_std']=panel[lag_cols].std(axis=1)
    panel=panel.drop(columns=lag_cols).dropna(subset=[TARGET]).sort_values(KEY)
    panel['split']=np.select([panel.year<=2010,panel.year==2011],['train','validation'],default='test')
    assert len(panel)==(754 if late else 1502) and not panel.duplicated(KEY).any()
    assert panel.groupby('split').year.agg(['min','max']).loc['train','max']<2011
    excluded=KEY+['cutoff','split',TARGET]
    columns=[k for k in panel if k not in excluded]
    assert set(columns).isdisjoint(excluded)
    Path('data/features/wheat_late_columns.txt' if late else 'data/features/feature_columns.txt').write_text('\n'.join(columns)+'\n')
    panel.to_csv('data/features/wheat_late_features.csv' if late else 'data/features/yield_features.csv',index=False,float_format='%.6f')
    print(panel.groupby(['crop','split']).size())
    print(panel[columns].isna().sum().tail(3))
    print(panel.query("district=='INDORE' and year==2013").to_string(index=False))
    print(len(columns))
    for crop in panel.crop.unique():
        sample=panel[panel.crop==crop].iloc[0]
        block=weather.loc[sample.district].loc[sample.cutoff-pd.Timedelta(days=149 if late else 89):sample.cutoff]
        assert features(block)==features(pd.concat([block,weather.loc[sample.district].loc[sample.cutoff+pd.Timedelta(days=1):]]).loc[:sample.cutoff])
    assert longest(pd.Series([True,True,False,True]))==2
    assert longest(pd.Series([False,False]))==0
    print('checks OK')
if __name__=='__main__':
    build()
    build(late=True)
