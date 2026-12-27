import {createClient} from '@supabase/supabase-js'
import points from '../data/processed/points.csv?raw'

const element = id => document.getElementById(id)
const form = element('farm')
const status = element('status')
const fields = ['name','district','crop','area_ha','sowing_date']
for (const line of points.trim().split(/\r?\n/).slice(1)) {
  const district = line.split(',')[0]
  form.elements.district.add(new Option(district,district))
}
const url = import.meta.env.VITE_SUPABASE_URL
const key = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY
let editing = null
let userId = null
let revision = 0

function resetForm(){
  editing = null
  form.reset()
  element('save').textContent = 'खेत जोड़ें'
  element('cancel').hidden = true
}
element('cancel').onclick = resetForm

function renderFarm(row, remove){
  const card = document.createElement('article')
  const title = document.createElement('strong')
  title.textContent = row.name
  const details = document.createElement('p')
  details.textContent = [row.district,row.crop === 'Wheat' ? 'गेहूँ' : 'सोयाबीन',row.area_ha+' हेक्टेयर',row.sowing_date].join(' · ')
  const edit = document.createElement('button')
  edit.textContent = 'बदलें'
  edit.onclick = () => {
    editing = row.id
    for (const field of fields) form.elements[field].value = row[field]
    element('save').textContent = 'बदलाव सहेजें'
    element('cancel').hidden = false
    form.elements.name.focus()
  }
  const del = document.createElement('button')
  del.textContent = 'हटाएँ'
  del.onclick = () => {
    if (confirm('इस खेत को हटाएँ?')) remove(row.id)
  }
  card.append(title,details,edit,del)
  return card
}

if (!url || !key) {
  status.textContent = 'Google लॉगिन के लिए Supabase सेटअप बाकी है।'
} else {
  const client = createClient(url,key,{auth:{flowType:'pkce'}})
  const farms = element('farms')
  async function refresh(){
    const current = ++revision
    const {data,error} = await client.from('farms').select('id,name,district,crop,area_ha,sowing_date').order('created_at',{ascending:false})
    if (current !== revision) return
    if (error) {
      status.textContent = 'खेत लोड नहीं हुए। दोबारा कोशिश करें।'
      return
    }
    farms.replaceChildren(...data.map(row=>renderFarm(row,remove)))
  }
  async function save(query){
    const owner = userId
    element('save').disabled = true
    const {error,data} = await query.select('id').single()
    element('save').disabled = false
    if (owner !== userId) return
    if (error || !data) {
      status.textContent = 'बदलाव सहेजे नहीं गए। जानकारी जाँचें।'
      return
    }
    status.textContent = 'बदलाव सहेजे गए।'
    resetForm()
    await refresh()
  }
  function remove(id){return save(client.from('farms').delete().eq('id',id))}
  form.onsubmit = event => {
    event.preventDefault()
    const values = Object.fromEntries(new FormData(form))
    values.name = values.name.trim()
    const table = client.from('farms')
    save(editing ? table.update(values).eq('id',editing) : table.insert(values))
  }
  element('login').onclick = async () => {
    const {error} = await client.auth.signInWithOAuth({provider:'google',options:{redirectTo:location.origin+location.pathname}})
    if (error) status.textContent = 'Google लॉगिन शुरू नहीं हुआ।'
  }
  element('logout').onclick = async () => {
    const {error} = await client.auth.signOut({scope:'local'})
    if (error) status.textContent = 'लॉग आउट नहीं हुआ।'
  }
  client.auth.onAuthStateChange((event,session)=>{
    const next = session?.user.id ?? null
    element('login').disabled = false
    element('login').hidden = !!next
    element('logout').hidden = !next
    element('account').hidden = !next
    if (next === userId) return
    userId = next
    revision++
    farms.replaceChildren()
    resetForm()
    status.textContent = ''
    if (next) setTimeout(refresh,0)
  })
}
