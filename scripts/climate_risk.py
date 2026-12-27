from pathlib import Path
import pandas as pd
import numpy as np
import joblib
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import brier_score_loss, average_precision_score, roc_auc_score

def run():
    data=pd.read_csv('data/features/yield_features.csv')
    data=data[data.prior_yield_count>=2].copy()
    data['decline_pct']=100*(1-data.yield_kg_ha/data.prior_yield_mean)
    data['risk']=(data.yield_kg_ha<=.8*data.prior_yield_mean).astype(int)
    cols=[x for x in Path('data/features/feature_columns.txt').read_text().splitlines() if not x.startswith('prior_')]
    assert len(cols)==17 and data[cols].notna().all().all()
    predictions=[]
    for crop,d in data.groupby('crop'):
        for year in [2005,2006,2007,2008,2010,2011,2012,2013]:
            train=d[d.year<=year-2]
            test=d[d.year==year]
            assert train.year.max()<=year-2 and train.risk.nunique()==2
            rate=train.risk.mean()
            rates=train.groupby('district').risk.agg(['sum','size'])
            district=(rates['sum']+5*rate)/(rates['size']+5)
            scores={'Rate':np.full(len(test),rate),'District':test.district.map(district).fillna(rate)}
            models={'Logistic':make_pipeline(StandardScaler(),LogisticRegression(C=.1,max_iter=1000)),
                    'Forest':RandomForestClassifier(n_estimators=300,min_samples_leaf=15,random_state=42,n_jobs=2)}
            for name,model in models.items():
                model.fit(train[cols],train.risk)
                scores[name]=model.predict_proba(test[cols])[:,1]
                if year==2013:
                    path=f'models/risk/climate_risk_{crop}_{name}.joblib'
                    joblib.dump(dict(model=model,columns=cols,train_end=train.year.max(),crop=crop,decline_threshold=.2),path)
                    np.testing.assert_allclose(joblib.load(path)['model'].predict_proba(test[cols])[:,1],scores[name])
            for name,score in scores.items():
                result=test[['crop','district','year','cutoff','prior_yield_mean','yield_kg_ha','decline_pct','risk']].copy()
                result['model']=name
                result['probability']=score
                result['train_end']=train.year.max()
                predictions.append(result)
    p=pd.concat(predictions,ignore_index=True)
    assert p.probability.between(0,1).all() and not p.duplicated(['crop','district','year','model']).any()
    p.to_csv('reports/predictions/climate_risk_predictions.csv',index=False)
    rows=[]
    for (crop,model),g in p.groupby(['crop','model']):
        for period,s in [('rolling',g[g.year<=2011]),('recent',g[g.year>=2012]),*g.groupby('year')]:
            y=s.risk
            z=s.probability
            both=y.nunique()==2
            rows.append(dict(crop=crop,model=model,period=period,n=len(s),events=y.sum(),
                mean_probability=z.mean(),brier=brier_score_loss(y,z),
                ap=average_precision_score(y,z) if both else np.nan,
                auc=roc_auc_score(y,z) if both else np.nan))
    m=pd.DataFrame(rows)
    m.to_csv('reports/metrics/climate_risk_metrics.csv',index=False)
    print(m[m.period.isin(['rolling','recent'])].round(4).to_string(index=False))
    print(m[m.period.isin([2012,2013])].round(3).to_string(index=False))
    print(data.groupby('crop').risk.agg(['size','sum']))
    print(m[m.period.isin([2005,2006,2007,2008,2010,2011])].pivot(index=['crop','period'],columns='model',values='brier').round(3))
if __name__=='__main__':
    run()
