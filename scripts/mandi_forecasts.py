import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def run():
    data=pd.read_csv('data/processed/mp_mandi.csv',parse_dates=['date'])
    data=data[data.valid_price & data.crop.isin(['Soyabean','Wheat'])].copy()
    data.market=data.market.str.upper().str.strip()
    data=data[data.market.isin(['INDORE','BHOPAL','ITARSI'])].drop_duplicates()
    rows=[]
    future=[]
    for (crop,market),g in data.groupby(['crop','market']):
        obs=g.groupby('date').modal_rs_q.median().asfreq('D')
        price=obs.ffill(limit=7)
        assert obs.index.max()<=pd.Timestamp('2017-06-22')
        for h in [7,15,30]:
            x=pd.DataFrame({'last':price,'lag7':price.shift(7),'lag30':price.shift(30),
                'avg7':price.rolling(7,min_periods=1).mean(),'avg30':price.rolling(30,min_periods=10).mean(),
                'avg90':price.rolling(90,min_periods=60).mean(),
                'sin':np.sin(2*np.pi*price.index.dayofyear/365.25),
                'cos':np.cos(2*np.pi*price.index.dayofyear/365.25)})
            y=obs.shift(-h)
            x=x.fillna(x.expanding().median())
            origins=obs.index[(obs.index>='2016-01-01') & obs.notna() & y.notna() & x.notna().all(axis=1)]
            valid=(y.notna() & obs.notna() & x.notna().all(axis=1)).to_numpy()
            values=x.to_numpy()
            targets=y.to_numpy()
            for t in [*origins,obs.index[-1]]:
                pos=x.index.get_loc(t)
                mask=valid[:pos-h+1]
                X=values[:pos-h+1][mask]
                Y=targets[:pos-h+1][mask]
                assert len(Y)>100 and np.isfinite(values[pos]).all()
                center=X.mean(axis=0)
                scale=X.std(axis=0)
                scale[scale==0]=1
                Z=(X-center)/scale
                weights=np.linalg.solve(Z.T@Z+20*np.eye(Z.shape[1]),Z.T@(Y-Y.mean()))
                estimate=Y.mean()+(values[pos]-center)/scale@weights
                pred={'Last':obs[t],'Mean7':x.at[t,'avg7'],'RidgeAR':estimate}
                for name,value in pred.items():
                    row=dict(crop=crop,market=market,origin=t,target_date=t+pd.Timedelta(days=h),horizon=h,model=name,forecast=value)
                    if t==obs.index[-1]:
                        future.append(row)
                    else:
                        rows.append(dict(**row,actual=y[t],abs_error=abs(y[t]-value)))
    p=pd.DataFrame(rows)
    p.to_csv('reports/predictions/mandi_forecasts_backtest.csv',index=False)
    keys=['crop','market','horizon']
    m=p.groupby(keys+['model']).abs_error.agg(['size','mean']).reset_index()
    m.to_csv('reports/metrics/mandi_forecasts_metrics.csv',index=False)
    print(m.pivot(index=keys,columns='model',values='mean').round(1))
    print(p.groupby(['crop','horizon','model']).abs_error.mean().unstack().round(1))
    f=pd.DataFrame(future)
    f.to_csv('reports/predictions/mandi_forecasts.csv',index=False)
    print(f.query("market=='INDORE'").pivot(index=['crop','origin','target_date'],columns='model',values='forecast').round(1))
    print(f.groupby(['crop','market']).origin.max())
    pooled=p.groupby(['crop','horizon','model']).abs_error.mean().reset_index()
    winners=pooled.loc[pooled.groupby(['crop','horizon']).abs_error.idxmin()]
    f.merge(winners,on=['crop','horizon','model']).rename(columns={'abs_error':'backtest_mae'}).to_csv('reports/predictions/mandi_forecasts_selected.csv',index=False)
if __name__=='__main__':
    run()
