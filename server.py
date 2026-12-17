"""Prep & Plate personal recipe discovery + import server."""
import os,json,re,ipaddress,socket,hashlib
from urllib.parse import urlsplit
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent
AGENT='PrepPlatePersonal/3.0 (personal recipe reader)'

def public_https(url):
 p=urlsplit(url)
 if p.scheme!='https' or not p.hostname or p.username or p.password or p.port not in (None,443):raise ValueError('Paste a public HTTPS recipe link.')
 for item in socket.getaddrinfo(p.hostname,443,type=socket.SOCK_STREAM):
  if not ipaddress.ip_address(item[4][0]).is_global:raise ValueError('Private addresses are not allowed.')
 return url

def get(url):
 public_https(url)
 r=requests.get(url,headers={'User-Agent':AGENT},timeout=15,allow_redirects=False,stream=True)
 if 300<=r.status_code<400:raise ValueError('Please paste the final recipe URL instead of a redirect.')
 r.raise_for_status()
 if 'text/html' not in r.headers.get('content-type','').lower():raise ValueError('This link is not an HTML recipe page.')
 raw=b''
 for chunk in r.iter_content(16384):
  raw+=chunk
  if len(raw)>2500000:raise ValueError('Recipe page is too large.')
 return BeautifulSoup(raw,'html.parser')

def recipe_node(obj):
 if isinstance(obj,list):
  for x in obj:
   y=recipe_node(x)
   if y:return y
 if isinstance(obj,dict):
  types=obj.get('@type',[]);types=[types] if isinstance(types,str) else types
  if any(str(t).split('/')[-1]=='Recipe' for t in types):return obj
  for k in ('@graph','mainEntity','itemListElement'):
   if k in obj:
    y=recipe_node(obj[k])
    if y:return y
 return None

def text(x):
 if isinstance(x,str):return x.strip()
 if isinstance(x,dict):return str(x.get('text') or x.get('name') or x.get('value') or '').strip()
 return str(x or '').strip()

def norm(s):return re.sub(r'[^a-z0-9]+','',str(s).lower())

def ingredient_groups(soup,flat):
 """Read actual WPRM and Tasty recipe-card group DOM, not unrelated page headings."""
 groups=[]
 for selector,group_selector,item_selector in [
  ('.wprm-recipe-ingredient-group','.wprm-recipe-group-name','.wprm-recipe-ingredient'),
  ('.tasty-recipes-ingredients-body','.tasty-recipes-ingredients-header','li'),
 ]:
  containers=soup.select(selector)
  if not containers:continue
  for container in containers:
   heading=container.select_one(group_selector)
   title=heading.get_text(' ',strip=True) if heading else 'Ingredients'
   for li in container.select(item_selector):
    # WPRM stores quantities and units in dedicated spans; keep display text as matching hint.
    item=li.get_text(' ',strip=True)
    if item:groups.append((title,item))
  if groups:break
 # Another WPRM variant: ingredient group is a UL with a preceding group name
 if not groups:
  for ul in soup.select('.wprm-recipe-ingredients-container .wprm-recipe-ingredients'):
   prev=ul.find_previous_sibling(class_=re.compile('group-name'))
   title=prev.get_text(' ',strip=True) if prev else 'Ingredients'
   for li in ul.select('.wprm-recipe-ingredient'):
    groups.append((title,li.get_text(' ',strip=True)))
 result=[];pos=0
 for original in flat:
  title='Ingredients';a=norm(original)
  for j in range(pos,len(groups)):
   group,candidate=groups[j];b=norm(candidate)
   if a and b and (a==b or (len(a)>8 and a in b) or (len(b)>8 and b in a)):
    title=group;pos=j+1;break
  result.append({'text':original,'section':title})
 return result

def steps(value):
 if isinstance(value,list):return sum((steps(x) for x in value),[])
 if isinstance(value,dict):
  if 'itemListElement' in value:return steps(value['itemListElement'])
  t=text(value.get('text') or value.get('name') or '')
  return [t] if t else []
 return [value.strip()] if isinstance(value,str) and value.strip() else []

def import_recipe(url):
 soup=get(url);r=None
 for tag in soup.select('script[type="application/ld+json"]'):
  try:r=recipe_node(json.loads(tag.string or tag.get_text()))
  except (ValueError,TypeError):continue
  if r:break
 if not r:raise ValueError('No structured recipe found on this page. Try a different recipe link.')
 raw=r.get('recipeIngredient') or []
 if isinstance(raw,dict):raw=raw.get('itemListElement',[])
 if not isinstance(raw,list):raw=[raw]
 flat=[text(i) for i in raw if text(i)]
 image=r.get('image') or ''
 if isinstance(image,list):image=image[0] if image else ''
 if isinstance(image,dict):image=image.get('url','')
 serving=r.get('recipeYield',4)
 if isinstance(serving,list):serving=serving[0] if serving else 4
 if isinstance(serving,dict):serving=serving.get('value',4)
 m=re.search(r'\d+',str(serving));servings=int(m.group()) if m else 4
 nutrition=r.get('nutrition') or {}
 if not isinstance(nutrition,dict):nutrition={}
 return {'id':'url-'+hashlib.sha256(url.encode()).hexdigest()[:18], 'name':text(r.get('name')) or 'Imported Recipe',
         'source':url,'image':str(image),'servings':max(1,servings),'ingredients':ingredient_groups(soup,flat),
         'steps':steps(r.get('recipeInstructions') or []),'category':text(r.get('recipeCategory')) or 'Imported',
         'calories':text(nutrition.get('calories')),'protein':text(nutrition.get('proteinContent')),
         'carbs':text(nutrition.get('carbohydrateContent')),'fat':text(nutrition.get('fatContent')),
         'prepTime':text(r.get('prepTime')),'cookTime':text(r.get('cookTime'))}

class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT),**kwargs)
 def reply(self,data,status=200):
  raw=json.dumps(data).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
 def do_GET(self):
  from urllib.parse import urlsplit,parse_qs
  u=urlsplit(self.path)
  if u.path=='/health':return self.reply({'ok':True})
  if u.path=='/api/search':
   q=parse_qs(u.query).get('q',[''])[0].strip()[:80]
   if not q:return self.reply({'meals':[]})
   try:
    r=requests.get('https://www.themealdb.com/api/json/v1/1/search.php',params={'s':q},timeout=15)
    r.raise_for_status();return self.reply(r.json())
   except Exception:return self.reply({'error':'Recipe search temporarily unavailable.'},502)
  if u.path not in ('/','/index.html','/manifest.json','/sw.js','/icon.svg','/app.js'):
   return self.reply({'error':'Not found'},404)
  return super().do_GET()
 def do_POST(self):
  if self.path!='/api/import':return self.reply({'error':'Not found'},404)
  try:
   n=int(self.headers.get('Content-Length',0))
   if not 0<n<=5000:raise ValueError('Invalid request size')
   url=json.loads(self.rfile.read(n)).get('url','')
   return self.reply(import_recipe(url))
  except Exception as e:return self.reply({'error':str(e)},400)
if __name__=='__main__':
 port=int(os.environ.get('PORT','8000'));ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
