from pathlib import Path
import pandas as pd
import numpy as np
import joblib
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error,root_mean_squared_error,r2_score

TARGET='yield_kg_ha'
def models():
    return {
        'History':make_pipeline(SimpleImputer(strategy='median')),
        'Ridge':make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=20)),
        'Forest':make_pipeline(SimpleImputer(strategy='median'),RandomForestRegressor(
            n_estimators=250,min_samples_leaf=5,max_features=0.75,random_state=42,n_jobs=2))
    }

def evaluate():
    metrics=[]
    forecasts=[]
    for crop,day in [('Soyabean',90),('Wheat',90),('Wheat',150)]:
        late=day==150
        data=pd.read_csv('data/features/wheat_late_features.csv' if late else 'data/features/yield_features.csv')
        data=data[data.crop==crop].copy()
        columns=Path('data/features/wheat_late_columns.txt' if late else 'data/features/feature_columns.txt').read_text().splitlines()
        assert len(columns)==len(set(columns)) and not set(columns).intersection([TARGET,'year','split','cutoff','crop','district'])
        assert not data.duplicated(['district','year']).any()
        train=data[data.split=='train']
        assert train.year.max()==2010
        print(crop,day,len(train))
        for name,model in models().items():
            inputs=['prior_yield_mean'] if name=='History' else columns
            model.fit(train[inputs],train[TARGET])
            artifact={'model':model,'inputs':inputs,'crop':crop,'day':day,'train_end':2010}
            path=f'models/yield/{crop}_{day}_{name}.joblib'
            joblib.dump(artifact,path)
            restored=joblib.load(path)['model']
            for split in ['validation','test']:
                sample=data[data.split==split].copy()
                assert sample.year.min()>train.year.max()
                if name=='History':
                    pred=restored.transform(sample[inputs]).ravel()
                else:
                    pred=restored.predict(sample[inputs])
                    np.testing.assert_allclose(pred,model.predict(sample[inputs]))
                assert np.isfinite(pred).all()
                sample=sample[['district','year','crop','cutoff',TARGET]].assign(day=day,model=name,split=split,predicted=pred)
                sample['abs_error']=(sample.predicted-sample[TARGET]).abs()
                forecasts.append(sample)
                for label,group in [('all',sample),*sample.groupby('year')]:
                    y=group[TARGET]
                    z=group.predicted
                    metrics.append(dict(crop=crop,day=day,model=name,split=split,year=label,n=len(group),
                        mae=mean_absolute_error(y,z),rmse=root_mean_squared_error(y,z),r2=r2_score(y,z),bias=(z-y).mean()))
    results=pd.DataFrame(metrics)
    predictions=pd.concat(forecasts,ignore_index=True)
    results.to_csv('reports/metrics/yield_models_metrics.csv',index=False)
    predictions.to_csv('reports/predictions/yield_models_predictions.csv',index=False)
    print(results[results.year=='all'].round(2).to_string(index=False))
    wheat=predictions.query("crop=='Wheat' and split=='test'")
    paired=wheat.pivot(index=['district','year','model',TARGET],columns='day',values='abs_error')
    assert len(paired)==303 and paired.notna().all().all()
    paired['gain']=paired[90]-paired[150]
    paired.to_csv('reports/metrics/wheat_paired_errors.csv')
    print(paired.groupby('model').gain.agg(['mean',lambda x:(x>0).sum()]))
    print(paired.groupby(['model','year']).gain.mean())
if __name__=='__main__':
    evaluate()
