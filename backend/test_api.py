from fastapi.testclient import TestClient
from backend.main import app
client=TestClient(app)
for crop in ['Soyabean','Wheat']:
    params=dict(crop=crop,district='Indore',year=2013)
    y=client.get('/api/yield',params=params)
    assert y.status_code==200,y.text
    r=client.get('/api/risk',params=params)
    assert r.json()['decline_probability']==y.json()['decline_probability']
    assert 0<=r.json()['decline_probability']<=1
    for h in [7,15,30]:
        m=client.get('/api/mandi',params=dict(crop=crop,horizon=h))
        assert len(m.json()['forecasts'])==3
    body=dict(crop=crop,weather=[dict(rain_mm=1,min_c=20,max_c=30)]*90,prior_yields_kg_ha=[1000,1200])
    assert client.post('/api/predict',json=body).status_code==200
    body['weather'].pop()
    assert client.post('/api/predict',json=body).status_code==422
    scenario=dict(crop=crop,area_ha=2,yield_kg_ha=1000,rain_mm=500,price_rs_q=2000,cultivation_rs=20000,transport_rs=1000,commission_pct=1)
    p=client.post('/api/profit',json=scenario).json()
    assert p['original']['profit_rs']==18600 and p['profit_change_rs']==0
    scenario['yield_change_pct']=-50
    assert client.post('/api/profit',json=scenario).json()['changed']['profit_rs']==-1200
    print(crop,y.json()['yield_kg_ha'],r.json()['decline_probability'])
assert client.get('/api/mandi?crop=Wheat&horizon=10').status_code==422
assert client.get('/api/risk?crop=Wheat&district=unknown').status_code==404
assert client.get('/docs').status_code==200
print('API checks passed')
assert client.get('/').status_code==200
assert len(client.get('/api/districts').json())==51
assert client.get('/api/ndvi?lat=0&lon=75').status_code==422
assert client.get('/api/ndvi?lat=22&lon=75&end=2017-01-01').status_code==422
assert client.get('/api/mandi?crop=Wheat&market=unknown').status_code==404
for prompt,topic in [('उपज कितनी है','yield'),('mandi ka bhav','market'),('profit','profit'),('NDVI','ndvi'),('risk','risk')]:
    assert topic in client.post('/api/assistant',json={'question':prompt}).json()['topics']
assert client.post('/api/assistant',json={'question':'x'*351}).status_code==422
assert client.post('/api/profit',json={**scenario,'commission_pct':101}).status_code==422
assert client.post('/api/profit',json={**scenario,'commission_pct':60,'commission_change_pct':100}).status_code==422
assert client.post('/api/predict',json={**body,'weather':[dict(rain_mm=1,min_c=31,max_c=30)]*90}).status_code==422
print('Dashboard, input validation and assistant checks passed')
