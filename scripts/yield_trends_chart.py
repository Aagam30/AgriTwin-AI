import pandas as pd,joblib,numpy as np
import matplotlib.pyplot as plt
p=pd.read_csv('reports/predictions/yield_trends_predictions.csv')
f=pd.read_csv('data/features/yield_trends_features.csv')
assert (p.train_end<=p.year-2).all()
fig,axes=plt.subplots(1,3,figsize=(14,5),sharey=True)
for ax,(key,g) in zip(axes,p.groupby(['crop','day'])):
    crop,day=key
    assert g.groupby('model').size().nunique()==1
    for name,color in [('History','#153144'),('ForestTrend','#008575'),('RidgeTrend','#ba6918')]:
        vals=g[g.model==name].groupby('year').abs_error.mean()
        ax.plot(vals.index,vals,'o-',label=name,color=color)
        if name!='History':
            saved=joblib.load(f'models/yield/yield_trends_{crop}_{day}_{name}.joblib')
            x=f.query('crop==@crop and day==@day and year==2013').sort_values('district')
            y=g.query('model==@name and year==2013').sort_values('district')
            np.testing.assert_allclose(saved['model'].predict(x[saved['inputs']]),y.predicted)
    ax.axvspan(2011.5,2013.5,color='#e2e7ea',alpha=.6)
    ax.set(title=f'{crop} | Day {day}',xticks=vals.index,xlabel='Crop year')
    ax.tick_params(axis='x',rotation=45)
    ax.grid(alpha=.2)
axes[0].set_ylabel('Mean absolute error (kg/ha)')
axes[0].legend(frameon=False)
fig.suptitle('Rolling-year validation | Shaded years previously evaluated in initial benchmarks')
fig.tight_layout()
fig.savefig('reports/figures/yield_trends_errors.png',dpi=160)
print('verified',len(p))
