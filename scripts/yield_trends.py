import pandas as pd
import numpy as np
from pathlib import Path
import joblib
from yield_models import models,TARGET
from sklearn.metrics import mean_absolute_error,root_mean_squared_error,r2_score

def trend_features(data):
    rows=[]
    for _,group in data.groupby('district'):
        for row in group.itertuples():
            prior=group[group.year.between(row.year-7,row.year-2)]
            assert (prior.year<=row.year-2).all()
            slope=level=np.nan
            if len(prior)>=3:
                slope,level=np.polyfit(prior.year-row.year,prior[TARGET],1)
            rows.append(dict(district=row.district,year=row.year,trend_slope=slope,
                             trend_projection=level,trend_count=len(prior)))
    return data.merge(pd.DataFrame(rows),on=['district','year'],validate='1:1')

def run():
    predictions=[]
    features=[]
    for crop,day in [('Soyabean',90),('Wheat',90),('Wheat',150)]:
        late=day==150
        data=pd.read_csv('data/features/wheat_late_features.csv' if late else 'data/features/yield_features.csv')
        data=trend_features(data[data.crop==crop].copy())
        features.append(data.assign(day=day))
        cols=Path('data/features/wheat_late_columns.txt' if late else 'data/features/feature_columns.txt').read_text().splitlines()
        extended=cols+['trend_slope','trend_projection','trend_count']
        for year in range(2005,2014):
            if year==2009:continue
            train=data[data.year<=year-2]
            val=data[data.year==year]
            assert train.year.max()<=year-2 and len(val)>0
            for name,model in models().items():
                variants={'History':['prior_yield_mean']} if name=='History' else {name:cols,name+'Trend':extended}
                for label,inputs in variants.items():
                    model.fit(train[inputs],train[TARGET])
                    pred=model.transform(val[inputs]).ravel() if name=='History' else model.predict(val[inputs])
                    assert np.isfinite(pred).all()
                    result=val[['district','year','crop',TARGET]].assign(day=day,model=label,predicted=pred,train_end=train.year.max())
                    predictions.append(result)
                    if year==2013 and label.endswith('Trend'):
                        joblib.dump(dict(model=model,inputs=inputs,train_end=train.year.max(),crop=crop,day=day),f'models/yield/yield_trends_{crop}_{day}_{label}.joblib')
    pd.concat(features).to_csv('data/features/yield_trends_features.csv',index=False)
    p=pd.concat(predictions,ignore_index=True)
    p['abs_error']=(p.predicted-p[TARGET]).abs()
    assert not p.duplicated(['district','year','crop','day','model']).any()
    p.to_csv('reports/predictions/yield_trends_predictions.csv',index=False)
    stats=[]
    for keys,g in p.groupby(['crop','day','model']):
        for period,part in [('all',g),('through2011',g[g.year<=2011]),('2012-13',g[g.year>=2012]),*g.groupby('year')]:
            y=part[TARGET]
            z=part.predicted
            stats.append((*keys,period,len(part),mean_absolute_error(y,z),root_mean_squared_error(y,z),r2_score(y,z)))
    m=pd.DataFrame(stats,columns=['crop','day','model','period','n','mae','rmse','r2'])
    m.to_csv('reports/metrics/yield_trends_metrics.csv',index=False)
    print(m[m.period.isin(['all','through2011'])].round(2).to_string(index=False))
    yearly=p.groupby(['crop','day','year','model']).abs_error.mean().unstack()
    print(yearly.round(1).to_string())
    print((yearly[['RidgeTrend','ForestTrend']].lt(yearly.History,axis=0)).groupby(level=[0,1]).sum())
if __name__=='__main__':
    run()
