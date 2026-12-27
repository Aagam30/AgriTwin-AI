from pathlib import Path
import requests, concurrent.futures
def download(item):
 name,url=item
 if Path(name).exists():return
 try:
  r=requests.get(url,timeout=45)
  r.raise_for_status()
  Path(name).write_bytes(r.content)
  print(name,len(r.content))
 except Exception as e:print(name,e)
import csv
with open('data/processed/points.csv',newline='') as source:
 locations=[(r['district'].title(),r['lat'],r['lon']) for r in csv.DictReader(source)]
jobs=[('data/raw/crops/crop.csv','https://raw.githubusercontent.com/ritveek19/EDA_CropProduction/HEAD/crop_production.csv')]
for crop in ['Wheat','Soyabean','Kabuli Chana (Chickpeas-White)']:
 for year in range(2008,2018):
  jobs.append((f'data/raw/mandi/{crop}_{year}.csv',f'https://raw.githubusercontent.com/iancovert/Agmarknet/HEAD/{crop}/{year}.csv'))
for city,lat,lon in locations:
 jobs.insert(0,('data/raw/weather/'+city+'.json',f'https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M_MAX,T2M_MIN,PRECTOTCORR&community=AG&longitude={lon}&latitude={lat}&start=19970101&end=20171231&format=JSON'))
with concurrent.futures.ThreadPoolExecutor(5) as t:list(t.map(download,jobs))

