const $ = id => document.getElementById(id)
const words = {
 account:['प्रोफ़ाइल और खेत','Profile and farms'],login:['Google से लॉगिन या पंजीकरण','Sign in or register with Google'],
 logout:['लॉग आउट','Sign out'],name:['नाम','Name'],village:['गाँव','Village'],saveProfile:['प्रोफ़ाइल सहेजें','Save profile'],
 farms:['मेरे खेत','My farms'],farmName:['खेत का नाम','Farm name'],area:['क्षेत्रफल (हेक्टेयर)','Area (ha)'],
 saveFarm:['खेत सहेजें','Save farm'],useFarm:['खेत चुनें','Use farm'],removeFarm:['हटाएँ','Delete'],
 confirmFarm:['यह खेत हटाएँ?','Delete this farm?'],saved:['सहेज लिया','Saved'],
 unavailable:['Google लॉगिन अभी उपलब्ध नहीं है।','Google sign-in is unavailable.'],
 failed:['लॉगिन विफल। फिर कोशिश करें।','Sign-in failed. Try again.'],
 satellite:['उपग्रह मानचित्र','Satellite map'],lat:['अक्षांश','Latitude'],lon:['देशांतर','Longitude'],
 end:['अंतिम तारीख','End date'],view:['NDVI देखें','View NDVI'],locate:['मेरी जगह','My location'],
 satHelp:['उदाहरण के निर्देशांक बदलें। चुनी तारीख तक पिछले 30 दिनों में 400 × 400 मीटर का क्षेत्र देखें। यह खेत की सीमा या रोग की पहचान नहीं है।','Replace the sample coordinates. View a 400 × 400 m area from the previous 30 days. This does not identify field boundaries or disease.'],
 legend:['कम वनस्पति ← NDVI → अधिक वनस्पति','Low vegetation ← NDVI → high vegetation'],
 mask:['धूसर रंग में बादल, पानी या अनुपलब्ध पिक्सेल हैं। उत्तर ऊपर है।','Grey marks clouds, water or unavailable pixels. North is up.'],
 clear:['उपयोगी क्षेत्र','Usable area'],mean:['औसत NDVI','Mean NDVI'],
 mapError:['चित्र उपलब्ध नहीं है। स्थान या तारीख बदलें।','Image unavailable. Try another location or date.'],
 gpsError:['स्थान नहीं मिला। निर्देशांक भरें।','Location unavailable. Enter coordinates manually.'],

 region:['मध्य प्रदेश','Madhya Pradesh'],title:['किसान डैशबोर्ड','Farm dashboard'],
 crop:['फसल','Crop'],soy:['सोयाबीन','Soybean'],wheat:['गेहूँ','Wheat'],
 district:['जिला','District'],year:['फसल वर्ष','Crop year'],yield:['अनुमानित उपज','Estimated yield'],
 unit:['किलो प्रति हेक्टेयर','kg per hectare'],risk:['उपज घटने का जोखिम','Yield decline risk'],
 riskHelp:['कम से कम 20% गिरावट की संभावना। चेतावनी के लिए सत्यापित नहीं।','Probability of a decline of at least 20%. Not validated for alerts.'],
 custom:['अपने मौसम के आँकड़े डालें','Use your weather data'],
 weatherHelp:['पहले 90 दिनों की बारिश (मिमी), न्यूनतम और अधिकतम तापमान (°C) क्रम से भरें। सोयाबीन के लिए 1 जून, गेहूँ के लिए 1 अक्टूबर से।','Enter 90 daily rows of rainfall (mm), minimum and maximum temperature (°C), starting June 1 for soybean or October 1 for wheat.'],
 history:['2 से 4 साल पहले की 2 या 3 उपज (किलो/हेक्टेयर)','2 or 3 yields from years 2–4 ago (kg/ha)'],
 csv:['CSV फ़ाइल','CSV file'],template:['CSV नमूना डाउनलोड करें','Download CSV template'],
 predict:['अनुमान देखें','Predict'],restore:['पुराने आँकड़े देखें','Return to archive'],
 market:['मंडी भाव','Mandi prices'],days:['दिन','days'],archive:['2017 के ऐतिहासिक अनुमान। आज के भाव उपलब्ध नहीं हैं।','Historical forecasts from 2017. Current prices unavailable.'],
 profit:['मुनाफ़ा और घाटा','Profit and loss'],changes:['बदलाव (%)','Changes (%)'],calculate:['गणना करें','Calculate'],
 area_ha:['रकबा (हेक्टेयर)','Area (ha)'],yield_kg_ha:['उपज (किलो/हेक्टेयर)','Yield (kg/ha)'],
 rain_mm:['बारिश (मिमी)','Rainfall (mm)'],price_rs_q:['भाव (₹/क्विंटल)','Price (₹/quintal)'],
 cultivation_rs:['खेती की लागत (₹)','Cultivation cost (₹)'],transport_rs:['कुल किराया (₹)','Transport (₹)'],
 commission_pct:['कमीशन (%)','Commission (%)'],rain:['बारिश','Rainfall'],price:['भाव','Price'],
 cultivation:['खेती की लागत','Cultivation cost'],transport:['किराया','Transport'],commission:['कमीशन','Commission'],
 before:['पहले','Before'],after:['बदलाव के बाद','After changes'],difference:['मुनाफ़े में बदलाव','Profit change'],
 range:['बारिश के अनुमान से संभावित सीमा','Rainfall sensitivity range'],online:['सेवा चालू','Connected'],
 offline:['सेवा बंद','Offline'],loading:['लोड हो रहा है…','Loading…'],error:['डेटा उपलब्ध नहीं है। जानकारी जाँचें।','Data unavailable. Check your inputs.'],
 bad:['90 पंक्तियाँ और 2 या 3 पुरानी उपज जाँचें।','Check the 90 rows and 2 or 3 past yields.'],
 historical:['ऐतिहासिक अनुमान • दिन 90 तक','Historical estimate • through day 90'],
 provided:['आपके आँकड़ों पर अनुमान • दिन 90','Estimate from your data • day 90'],
 origin:['आधार तिथि','As of'],target:['अनुमान की तारीख','Forecast date'],q:['प्रति क्विंटल','per quintal'],
 loss:['घाटा','Loss'],gain:['मुनाफ़ा','Profit']
}
Object.assign(words,{
 assistant:['कृषि सहायक','Farm assistant'],askHelp:['चुनी गई फसल और डैशबोर्ड के आँकड़ों पर सवाल पूछें।','Ask about the selected crop and dashboard results.'],
 question:['आपका सवाल','Your question'],ask:['पूछें','Ask'],
 unknown:['उपज, जोखिम, मंडी भाव, मुनाफ़ा या NDVI के बारे में पूछें।','Ask about yield, risk, mandi prices, profit or NDVI.'],
 missingProfit:['पहले मुनाफ़ा और घाटा में अपनी लागत और भाव भरकर गणना करें।','Calculate your scenario under Profit and loss first.'],
 missingMap:['पहले उपग्रह मानचित्र में अपना स्थान और तारीख चुनकर NDVI देखें।','Choose coordinates and a date in Satellite map, then view NDVI.'],
 noEstimate:['इस चयन के लिए उपज या जोखिम का अनुमान उपलब्ध नहीं है।','No estimate available for this selection.'],
 highest:['सबसे ऊँचा अनुमानित भाव','Highest forecast price'],
 selectCrop:['पहले सही फसल चुनें।','Select the requested crop first.'],
 notLive:['2017 का पुराना अनुमान, आज का भाव नहीं।','Historical forecast from 2017, not a current quote.'],
 weatherSource:['आपके मौसम के आँकड़े','Your weather observations']
})
const places={"AGAR MALWA": "आगर-मालवा", "ALIRAJPUR": "अलीराजपुर", "ANUPPUR": "अनूपपुर", "ASHOKNAGAR": "अशोकनगर", "BALAGHAT": "बालाघाट", "BARWANI": "बड़वानी", "BETUL": "बैतूल", "BHIND": "भिंड", "BHOPAL": "भोपाल", "BURHANPUR": "बुरहानपुर", "CHHATARPUR": "छतरपुर", "CHHINDWARA": "छिंदवाड़ा", "DAMOH": "दमोह", "DATIA": "दतिया", "DEWAS": "देवास", "DHAR": "धार", "DINDORI": "डिंडोरी", "GUNA": "गुना", "GWALIOR": "ग्वालियर", "HARDA": "हरदा", "HOSHANGABAD": "होशंगाबाद", "INDORE": "इंदौर", "JABALPUR": "जबलपुर", "JHABUA": "झाबुआ", "KATNI": "कटनी", "KHANDWA": "खंडवा", "KHARGONE": "खरगोन", "MANDLA": "मंडला", "MANDSAUR": "मंदसौर", "MORENA": "मुरैना", "NARSINGHPUR": "नरसिंहपुर", "NEEMUCH": "नीमच", "PANNA": "पन्ना", "RAISEN": "रायसेन", "RAJGARH": "राजगढ़", "RATLAM": "रतलाम", "REWA": "रीवा", "SAGAR": "सागर", "SATNA": "सतना", "SEHORE": "सीहोर", "SEONI": "सिवनी", "SHAHDOL": "शहडोल", "SHAJAPUR": "शाजापुर", "SHEOPUR": "श्योपुर", "SHIVPURI": "शिवपुरी", "SIDHI": "सीधी", "SINGRAULI": "सिंगरौली", "TIKAMGARH": "टीकमगढ़", "UJJAIN": "उज्जैन", "UMARIA": "उमरिया", "VIDISHA": "विदिशा"}
let lang=localStorage.getItem('language')==='en'?1:0
const t=k=>words[k][lang]
const place=x=>lang?x:places[x]||x
const fmt=x=>Number(x).toLocaleString('en-IN',{maximumFractionDigits:2})
const money=x=>'₹'+fmt(x)
const base=['area_ha','yield_kg_ha','rain_mm','price_rs_q','cultivation_rs','transport_rs','commission_pct']
const changes=['rain','yield','price','cultivation','transport','commission']
function input(key,id,min,max,initial){
 const label=document.createElement('label')
 label.innerHTML='<span data-t="'+key+'"></span><input type="number" step="any" required>'
 const box=label.lastChild
 Object.assign(box,{name:id,min,max,value:initial})
 return label
}
for(const id of base) $('base').append(input(id,id,['area_ha','yield_kg_ha','price_rs_q'].includes(id)?0.001:0,id==='commission_pct'?100:id==='rain_mm'?10000:1e8,''))
for(const id of changes) $('adjust').append(input(id,id+'_change_pct',-100,1000,0))
let questionId=0
let current,quotes,profit,connected=false,revision=0,marketRevision=0,profitRevision=0
function translateFarm(info){
 const {district,crop,area}=info.dataset
 info.textContent=place(district)+" · "+t(crop==="Wheat"?"wheat":"soy")+" · "+area+" ha"
}
function translate(){
 document.querySelectorAll("#savedFarms small").forEach(translateFarm)
 document.documentElement.lang=lang?'en':'hi'
 document.title='AgriTwin AI | '+t('title')
 $('horizon').setAttribute('aria-label',t('days'))
 $('lang').textContent=lang?'हिन्दी':'English'
 $('lang').lang=lang?'hi':'en'
 document.querySelectorAll('[data-t]').forEach(el=>el.textContent=t(el.dataset.t))
 for(const option of document.querySelectorAll('#district option,#farm [name=district] option')) option.textContent=place(option.value)
 $('health').textContent=t(connected?'online':'offline')
 render()
 renderMap()
}
$('lang').onclick=()=>{lang=1-lang;localStorage.setItem('language',lang?'en':'hi');translate()}
async function request(path,body){
 const res=await fetch(path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{})
 if(!res.ok) throw Error(res.status)
 return res.json()
}
function render(){
 $('estimate').textContent=current?.yield_kg_ha!=null?fmt(current.yield_kg_ha):'—'
 $('risk').textContent=current?.decline_probability!=null?fmt(current.decline_probability*100)+'%':'—'
 $('source').textContent=current?.error?t(current.error):current?t(current.cutoff?'historical':'provided')+(current.cutoff?' · '+current.cutoff:''):t('loading')
 $('quotes').innerHTML=quotes?.map(q=>'<article><b>'+place(q.market)+'</b><strong>'+money(q.forecast)+'</strong><small>'+t('q')+'</small><p>'+t('origin')+' '+q.origin+'<br>'+t('target')+' '+q.target_date+'</p></article>').join('')||t(quotes===false?'error':'loading')
 const card=(label,x)=>'<article>'+t(label)+'<strong>'+t(x.profit_rs<0?'loss':'gain')+' '+money(Math.abs(x.profit_rs))+'</strong>'+fmt(x.quantity_q)+' '+t('q').replace('per ','').replace('प्रति ','')+'</article>'
 $('result').innerHTML=profit?.error?t(profit.error):profit?'<div class="pair">'+card('before',profit.original)+card('after',profit.changed)+'</div>'+t('difference')+' '+money(profit.profit_change_rs)+'<p>'+t('range')+' '+profit.rain_sensitivity_rs.map(money).join(' – ')+'</p>':''
}
async function loadEstimate(body){
 clearAnswer()
 const id=++revision
 current=null
 render()
 try{
  const query=new URLSearchParams({crop:$('crop').value,district:$('district').value,year:$('year').value})
  const result=body?await request('/api/predict',body):await Promise.all([request('/api/yield?'+query),request('/api/risk?'+query)]).then(([y,r])=>({...y,decline_probability:r.decline_probability}))
  if(id===revision) current=result
 }catch{if(id===revision) current={error:'error'}}
 render()
}
async function loadQuotes(){
 clearAnswer()
 const id=++marketRevision
 quotes=null
 render()
 try{
  const result=await request('/api/mandi?crop='+$('crop').value+'&horizon='+$('horizon').value)
  if(id===marketRevision) quotes=result.forecasts
 }catch{if(id===marketRevision) quotes=false}
 render()
}
$('district').onchange=$('year').onchange=$('restore').onclick=()=>loadEstimate()
$('horizon').onchange=loadQuotes
$('crop').onchange=()=>{profit=null;profitRevision++;loadEstimate();loadQuotes()}
$('file').onchange=async()=>{if($('file').files.length) $('daily').value=await $('file').files[0].text()}
$('weather').onsubmit=e=>{
 e.preventDefault()
 const lines=$('daily').value.trim().split(/\r?\n/)
 if(lines[0].trim()==='rain_mm,min_c,max_c') lines.shift()
 const rows=lines.map(line=>line.split(',').map(v=>v.trim()?Number(v):NaN))
 const history=$('history').value.split(',').map(Number)
 if(rows.length!==90||rows.some(r=>r.length!==3||!r.every(Number.isFinite))||![2,3].includes(history.length)||history.some(v=>!Number.isFinite(v)||v<=0)){
  revision++;current={error:'bad'};render();return
 }
 loadEstimate({crop:$('crop').value,prior_yields_kg_ha:history,weather:rows.map(([rain_mm,min_c,max_c])=>({rain_mm,min_c,max_c}))})
}
$('scenario').oninput=()=>{profitRevision++;profit=null;render()}
$('scenario').onsubmit=async e=>{
 e.preventDefault()
 clearAnswer()
 profit=null
 render()
 const id=++profitRevision
 const data={crop:$('crop').value}
 for(const [key,value] of new FormData(e.target)) data[key]=Number(value)
 try{const result=await request('/api/profit',data);if(id===profitRevision)profit=result}
 catch{if(id===profitRevision)profit={error:'error'}}
 render()
}
let mapData, mapMessage, mapRevision=0
$('end').max=new Date().toISOString().slice(0,10)
function renderMap(){
 $('mapStatus').textContent=mapMessage?t(mapMessage):''
 $('mapView').hidden=!mapData
 if(!mapData)return
 $('summary').textContent=t('mean')+' '+mapData.mean_ndvi+' · '+t('clear')+' '+mapData.coverage_pct+'%'
 $('scene').textContent=mapData.date+' · '+mapData.scene
 const ctx=$('ndvi').getContext('2d')
 const palette=['#c89457','#e6c974','#bccb70','#78ac55','#3f854a','#14583a']
 mapData.pixels.forEach((row,y)=>row.forEach((v,x)=>{
   ctx.fillStyle=v===null?'#bbc3c5':palette[Math.max(0,Math.min(5,Math.floor(v*7)))]
   ctx.fillRect(x,y,1,1)
 }))
}
$('mapForm').oninput=()=>{mapRevision++;mapData=null;mapMessage=null;renderMap()}
$('locate').onclick=()=>{
 if(!navigator.geolocation){mapMessage='gpsError';renderMap();return}
 navigator.geolocation.getCurrentPosition(({coords})=>{
   $('lat').value=coords.latitude.toFixed(5)
   $('lon').value=coords.longitude.toFixed(5)
   $('mapForm').oninput()
 },()=>{mapMessage='gpsError';renderMap()},{timeout:10000})
}
$('mapForm').onsubmit=async e=>{
 e.preventDefault()
 clearAnswer()
 const id=++mapRevision
 mapData=null;mapMessage='loading';renderMap()
 const query=new URLSearchParams({lat:$('lat').value,lon:$('lon').value,end:$('end').value})
 try{
   const result=await request('/api/ndvi?'+query)
   if(id===mapRevision){mapData=result;mapMessage=null}
 }catch{if(id===mapRevision)mapMessage='mapError'}
 renderMap()
}
translate()
request('/health').then(()=>{connected=true;translate()}).catch(()=>{})
request('/api/districts').then(list=>{
 for(const name of list) $('district').add(new Option(place(name),name))
 accountForm.elements.district.innerHTML=$('district').innerHTML
 accountForm.elements.crop.innerHTML=$('crop').innerHTML
 $('district').value='INDORE'
 loadEstimate()
}).catch(()=>{current={error:'error'};render()})
loadQuotes()
const suggestions=['yield','risk','market','profit','satellite']
for(const key of suggestions){
 const button=document.createElement('button')
 button.type='button'
 button.dataset.t=key
 button.textContent=t(key)
 button.onclick=()=>{
   $('question').value=key==='satellite'?'NDVI':t(key)
   $('ask').requestSubmit()
 }
 $('suggestions').append(button)
}
function clearAnswer(){
 questionId++
 $('answers').textContent=''
}
document.querySelectorAll('select, #scenario, #mapForm, #weather, #lang').forEach(el=>{
 el.addEventListener('input',clearAnswer)
 el.addEventListener('change',clearAnswer)
})
$('lang').addEventListener('click',clearAnswer)
$('restore').addEventListener('click',clearAnswer)
function describe(topics,question,prices){
 const lines=[]
 const crop=$('crop').value
 const label=t(crop==='Wheat'?'wheat':'soy')
 const source=current?.cutoff?place(current.district)+' · '+current.cutoff:t('weatherSource')
 for(const topic of topics){
   if(topic==='yield'||topic==='risk'){
     if(current?.yield_kg_ha==null){lines.push(t('noEstimate'));continue}
     const value=topic==='yield'?fmt(current.yield_kg_ha)+' '+t('unit'):fmt(current.decline_probability*100)+'% · '+t('riskHelp')
     lines.push(label+' · '+source+'\n'+t(topic)+' '+value)
   }
   if(topic==='market'){
     const specific=prices.filter(q=>question.toUpperCase().includes(q.market)||question.includes(places[q.market]))
     const chosen=specific.length?specific:prices
     const best=chosen.reduce((a,b)=>a.forecast>b.forecast?a:b)
     lines.push(label+' · '+t('notLive')+'\n'+chosen.map(q=>place(q.market)+' · '+money(q.forecast)+' '+t('q')+' · '+q.target_date).join('\n'))
     if(chosen.length>1)lines.push(t('highest')+' · '+place(best.market))
   }
   if(topic==='profit'){
     if(!profit?.changed){lines.push(t('missingProfit'));continue}
     const amount=x=>t(x<0?'loss':'gain')+' '+money(Math.abs(x))
     lines.push(label+' · '+t('before')+' '+amount(profit.original.profit_rs)+'\n'+t('after')+' '+amount(profit.changed.profit_rs)+'\n'+t('difference')+' '+money(profit.profit_change_rs))
   }
   if(topic==='ndvi'){
     lines.push(mapData?mapData.date+' · '+t('mean')+' '+mapData.mean_ndvi+' · '+t('clear')+' '+mapData.coverage_pct+'%\n'+t('mask'):t('missingMap'))
   }
 }
 return lines.join('\n\n')||t('unknown')
}
$('ask').onsubmit=async event=>{
 event.preventDefault()
 const question=$('question').value.trim()
 const id=++questionId
 $('answers').textContent=t('loading')
 try{
   const {topics}=await request('/api/assistant',{question})
   if(id!==questionId)return
   const crop=$('crop').value
   if((crop==='Wheat'&&/soy|सोया/i.test(question))||(crop==='Soyabean'&&/wheat|गेह|gehu/i.test(question))){
     $('answers').textContent=t('selectCrop');return
   }
   let prices=[]
   if(topics.includes('market')){
     const horizon=question.match(/\b(7|15|30)\b/)?.[1]||$('horizon').value
     prices=(await request('/api/mandi?crop='+crop+'&horizon='+horizon)).forecasts
   }
   if(id===questionId)$('answers').textContent=describe(topics,question,prices)
 }catch{if(id===questionId)$('answers').textContent=t('error')}
}

const accountForm=$('farm')
const profileForm=$('profile')
let accountBusy=false
async function updateAccount(path='',method='GET',body){
 if(accountBusy)return
 accountBusy=true
 const status=$('accountStatus')
 try{
  if(path){
   const result=await fetch('/api/account'+path,{method,headers:{'Content-Type':'application/json','X-AgriTwin':'dashboard'},body:JSON.stringify(body)})
   if(!result.ok && result.status!==401)throw Error()
  }
  const result=await fetch('/api/account',{cache:'no-store'})
  if(!result.ok)throw Error()
  const {profile,farms,enabled}=await result.json()
  $('private').hidden=!profile
  $('login').hidden=!!profile||!enabled
  $('savedFarms').replaceChildren()
  status.dataset.t=profile?(path?'saved':''):!enabled?'unavailable':location.search.includes('login=failed')?'failed':''
  status.textContent=status.dataset.t?t(status.dataset.t):''
  if(!status.dataset.t)delete status.dataset.t
  if(!profile){
   profileForm.reset()
   accountForm.reset()
   $('email').textContent=''
   return
  }
  $('email').textContent=profile.email
  profileForm.elements.name.value=profile.name
  profileForm.elements.village.value=profile.village
  if(path==='/farms')accountForm.reset()
  for(const farm of farms){
   const row=document.createElement('article')
   const title=document.createElement('strong')
   title.textContent=farm.name
   const info=document.createElement('small')
   info.dataset.district=farm.district
   info.dataset.crop=farm.crop
   info.dataset.area=farm.area
   translateFarm(info)
   row.append(title,info)
   for(const key of ['useFarm','removeFarm']){
    const button=document.createElement('button')
    button.dataset.t=key
    button.textContent=t(key)
    button.onclick=()=>{
     if(key==='removeFarm'){
      if(confirm(t('confirmFarm')))updateAccount('/farms/'+farm.id,'DELETE')
      return
     }
     $('district').value=farm.district
     $('crop').value=farm.crop
     $('crop').dispatchEvent(new Event('change',{bubbles:true}))
     const area=document.querySelector('#scenario [name=area_ha]')
     area.value=farm.area
     area.dispatchEvent(new Event('input',{bubbles:true}))
     $('lat').value=farm.lat??""
     $('lon').value=farm.lon??""
     $('mapForm').dispatchEvent(new Event("input",{bubbles:true}))
     $('crop').focus()
    }
    row.append(button)
   }
   $('savedFarms').append(row)
  }
 }catch{
  status.dataset.t='error'
  status.textContent=t('error')
 }finally{accountBusy=false}
}
profileForm.onsubmit=e=>{
 e.preventDefault()
 updateAccount('/profile','PUT',Object.fromEntries(new FormData(profileForm)))
}
accountForm.onsubmit=e=>{
 e.preventDefault()
 const data=Object.fromEntries(new FormData(accountForm))
 for(const key of ['lat','lon'])data[key]=data[key]===''?null:Number(data[key])
 updateAccount('/farms','POST',data)
}
$('logout').onclick=()=>updateAccount('/logout','POST').then(()=>location.replace('/'))
if(location.hash==='#account')$('account').open=true
updateAccount()
