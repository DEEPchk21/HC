import json,re
from html import unescape
import tls_client

def extract_token(html):
 m=re.search(r'id="nav-global-location-data-modal-action".*?data-a-modal="([^"]+)"',html)
 if m:
  try:
   d=json.loads(unescape(m.group(1).replace('&quot;','"')))
   t=d.get('ajaxHeaders',{}).get('anti-csrftoken-a2z')
   if t:return t
  except json.JSONDecodeError:pass
 for p in [r'anti-csrftoken-a2z"\s*:\s*"([^"]+)"',r'CSRF_TOKEN\s*[:=]\s*"(.+?)"',r'csrfToken\s*[:=]\s*"(.+?)"',r'csrf\s*[:=]\s*"(.+?)"']:
  m=re.search(p,html)
  if m:return m.group(1)
 return ''

def main():
 locale,country='ES','GB'
 base=f'https://www.amazon.{locale}/'
 s=tls_client.Session(client_identifier='chrome_112',random_tls_extension_order=True)
 s.headers.update({'Accept-Language':'es-ES,es;q=0.9,en-US;q=0.8,en;q=0.7','Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8','Connection':'keep-alive','Upgrade-Insecure-Requests':'1'})
 token=''
 for _ in range(2):
  r=s.get(base);html=r.text;token=extract_token(html)
  if token:break
 
 if not token:
  open('Failed-Amazon-Page.html','w',encoding='utf-8').write(html)
  print('Dev:DashSab.')
 else:
  h={'anti-csrftoken-a2z':token,'Referer':base,'Origin':base.rstrip('/')}
  p={'deviceType':'desktop','pageType':'Gateway','storeContext':'NoStoreName','actionSource':'desktop-modal'}
  r=s.get(f'{base}portal-migration/hz/glow/get-rendered-address-selections',headers=h,params=p)
  csrf=extract_token(r.text)
  if not csrf:
   open('Failed-Glow-Page.html','w',encoding='utf-8').write(r.text)
   print('Dev:DashSab - WARN: No se pudo obtener el token CSRF.')
  else:
   h.update({'anti-csrftoken-a2z':csrf,'Content-Type':'application/json'})
   r=s.post(f'{base}portal-migration/hz/glow/address-change',headers=h,params={'actionSource':'glow'},json={'locationType':'COUNTRY','district':country,'countryCode':country,'deviceType':'web','storeContext':'generic','pageType':'Gateway','actionSource':'glow'})
   print(f'Dev:DashSab - HTTP: {r.status_code}')
   print(r.text[:300])
 
 for path in ['gp/css/homepage.html','gp/cart/view.html','cpe/yourpayments/wallet','gp/buy/spc/handlers/display.html','gp/aw/c','prime']:
  try:s.get(base+path,allow_redirects=True)
  except:pass
 
 cookies={k:v for k,v in s.cookies.items()}
 with open('cookies.json','w',encoding='utf-8') as f:json.dump(cookies,f,indent=2)
 print('Dev:DashSab - Cookies:','; '.join(f'{k}={v}' for k,v in cookies.items()))
 print(f'Dev:DashSab - Total cookies: {len(cookies)}')

if __name__=='__main__':main()
