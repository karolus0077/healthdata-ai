import json,csv,math,datetime,urllib.request,pathlib,time
OUT=pathlib.Path('site'); OUT.mkdir(exist_ok=True)
IND={'SP.DYN.LE00.IN':('Długość życia','lata','Demografia'),'SP.POP.TOTL':('Ludność','osoby','Demografia'),'SH.XPD.CHEX.GD.ZS':('Wydatki bieżące na zdrowie','% PKB','System ochrony zdrowia'),'SH.DYN.MORT':('Umieralność dzieci poniżej 5 lat','na 1000 żywych urodzeń','Demografia'),'SH.IMM.MEAS':('Szczepienia przeciw odrze (12–23 mies.)','%','Profilaktyka'),'SH.STA.SUIC.P5':('Umieralność samobójcza','na 100 000 osób','Zdrowie psychiczne'),'SH.STA.DIAB.ZS':('Rozpowszechnienie cukrzycy (20–79 lat)','%','Diabetologia')}
COUNTRIES={'POL':'Polska','DEU':'Niemcy','FRA':'Francja','CZE':'Czechy','SVK':'Słowacja','ITA':'Włochy','ESP':'Hiszpania','SWE':'Szwecja','NLD':'Holandia'}
def get(url):
 for i in range(3):
  try:
   with urllib.request.urlopen(url,timeout=40) as r: return json.load(r)
  except Exception:
   if i==2: raise
   time.sleep(2**i)
def main():
 now=datetime.datetime.now(datetime.timezone.utc).isoformat(); rows=[]
 for code,(name,unit,category) in IND.items():
  url=f'https://api.worldbank.org/v2/country/{";".join(COUNTRIES)}/indicator/{code}?format=json&source=2&date=2000:{datetime.date.today().year}&per_page=1000'
  page=1; count=0
  while True:
   meta,data=get(url+'&page='+str(page)); updated=datetime.date.fromisoformat(meta['lastupdated']).isoformat()
   for r in data or []:
    v=r['value']; country=r['countryiso3code']; year=r['date']
    if v is None or country not in COUNTRIES: continue
    if not isinstance(v,(int,float)) or not math.isfinite(v) or not year.isdigit(): raise ValueError('Nieprawidłowy rekord')
    rows.append(dict(code=code,name=name,unit=unit,category=category,country=COUNTRIES[country],year=int(year),value=v,source='Bank Światowy — WDI',url=f'https://data.worldbank.org/indicator/{code}',updated=updated,fetched=now));count+=1
   if page>=int(meta['pages']): break
   page+=1
  if not count: raise ValueError('Brak danych: '+code)
 keys={(r['code'],r['country'],r['year']) for r in rows}
 if len(keys)!=len(rows): raise ValueError('Duplikaty')
 rows.sort(key=lambda r:(r['code'],r['country'],r['year']))
 (OUT/'data.json').write_text(json.dumps({'fetched':now,'rows':rows},ensure_ascii=False),encoding='utf-8')
 with (OUT/'data.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print('Pobrano',len(rows),'obserwacji')
if __name__=='__main__': main()
