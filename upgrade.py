from pathlib import Path
p=Path('app.js')
if not p.exists():raise SystemExit('Place this script beside your v3 app.js file.')
s=p.read_text()
if 'function grocery(){' not in s or "if(page==='Planner')" not in s:raise SystemExit('This patch requires the Prep & Plate v3 app.js. No changes made.')
if 'autoGenerateWeek' in s:raise SystemExit('Already upgraded.')
start=s.index("if(page==='Planner')")
end=s.index("if(page==='Groceries')",start)
planner='''if(page==='Planner'){html=`<h2>Weekly meal planner</h2><div class="card"><h3>Let Prep & Plate plan your week</h3><p class="muted">Generate breakfast, lunch and dinner for seven days from your saved recipes and free recipe suggestions. You can replace just one meal without changing the rest.</p><div class="stack">${button('✨ Generate my week','autoGenerateWeek')}${button('🔄 Replace every meal','autoGenerateWeek','','secondary')}</div>${status?`<p class="status" role="status">${esc(status)}</p>`:''}</div>`;for(let day of ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']){html+=`<div class="card"><h3>${day}</h3>`;for(let meal of ['Breakfast','Lunch','Dinner']){let key=day+'|'+meal,r=find(db.plan[key]);html+=`<div class="row ingredient"><div style="flex:1"><span class="muted">${meal}</span><strong style="display:block">${r?esc(r.name):'Not planned yet'}</strong></div><div class="stack">${r?button('View','view',r.id,'ghost'):''}${button('↻ Replace','replaceMeal',key,'secondary')}</div></div>`}html+='</div>'}html+=button('Open grocery list','page','Groceries')}
'''
s=s[:start]+planner+s[end:]
anchor="async function api(path,options)"
if anchor not in s:raise SystemExit('Could not find API helper. No changes made.')
helpers='''const DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
const SLOTS=DAYS.flatMap(day=>['Breakfast','Lunch','Dinner'].map(meal=>day+'|'+meal));
function isBreakfast(r){return /breakfast|pancake|waffle|oat|egg|toast|porridge|omelet|smoothie|granola|muffin|french toast/i.test((r.name||'')+' '+(r.category||''))}
function pickRecipe(meal,used,previous){let pool=db.recipes.filter(r=>meal==='Breakfast'?isBreakfast(r):!isBreakfast(r));if(!pool.length)pool=db.recipes.slice();let options=pool.filter(r=>r.id!==previous&&!used.has(r.id));if(!options.length)options=pool.filter(r=>r.id!==previous);if(!options.length)options=pool;return options[Math.floor(Math.random()*options.length)]||null}
async function ensureMealPool(){if(db.recipes.length>=12&&db.recipes.some(isBreakfast))return;const terms=['egg','pancake','chicken','salmon','pasta','rice','beef','soup','vegetarian','curry'];for(let term of terms){try{let j=await api('/api/search?q='+encodeURIComponent(term));for(let m of j.meals||[])addSaved(convert(m))}catch(e){}if(db.recipes.length>=30)break}}
async function autoPlan(slot){status='Finding meal ideas…';render();await ensureMealPool();if(!db.recipes.length){status='No recipes available. Save some recipes first.';render();return}let used=new Set(Object.values(db.plan).filter(Boolean));if(slot){let previous=db.plan[slot],meal=slot.split('|')[1],r=pickRecipe(meal,used,previous);if(r)db.plan[slot]=r.id}else{used=new Set();for(let key of SLOTS){let r=pickRecipe(key.split('|')[1],used,null);if(r){db.plan[key]=r.id;used.add(r.id)}}}db.checked={};db.prepChecked={};save();status=slot?'That meal has been replaced.':'Your week is ready!';render()}
'''
s=s.replace(anchor,helpers+anchor,1)
needle="if(a==='page')return handlePage(v);"
if needle not in s:raise SystemExit('Could not locate action handler. No changes made.')
s=s.replace(needle,needle+"if(a==='autoGenerateWeek')return autoPlan(null);if(a==='replaceMeal')return autoPlan(v);",1)
p.with_suffix('.js.bak').write_text(s if False else Path('app.js').read_text())
p.write_text(s)
print('Updated app.js. Original saved as app.js.bak.')
