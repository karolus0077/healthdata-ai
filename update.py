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
import itertools,statistics,urllib.parse
COUNTRIES.update({'AUT':'Austria','BEL':'Belgia','BGR':'Bułgaria','HRV':'Chorwacja','CYP':'Cypr','DNK':'Dania','EST':'Estonia','FIN':'Finlandia','GRC':'Grecja','HUN':'Węgry','IRL':'Irlandia','LVA':'Łotwa','LTU':'Litwa','LUX':'Luksemburg','MLT':'Malta','PRT':'Portugalia','ROU':'Rumunia','SVN':'Słowenia','GBR':'Wielka Brytania','USA':'USA','CAN':'Kanada','JPN':'Japonia','AUS':'Australia','NOR':'Norwegia','CHE':'Szwajcaria','UKR':'Ukraina'})
IND.update({'SH.MED.BEDS.ZS':('Łóżka szpitalne','na 1000 osób','System ochrony zdrowia'),'SH.MED.PHYS.ZS':('Lekarze','na 1000 osób','System ochrony zdrowia'),'SH.MED.NUMW.P3':('Pielęgniarki i położne','na 1000 osób','System ochrony zdrowia'),'SH.XPD.CHEX.PC.CD':('Bieżące wydatki na zdrowie na osobę','USD bieżące','System ochrony zdrowia'),'SH.XPD.OOPC.CH.ZS':('Wydatki bezpośrednie gospodarstw domowych','% bieżących wydatków na zdrowie','System ochrony zdrowia'),'SH.IMM.IDPT':('Szczepienia DTP (12–23 mies.)','%','Profilaktyka'),'SH.STA.MMRT':('Umieralność matek (szacunek modelowy)','na 100 000 żywych urodzeń','Demografia'),'SP.DYN.IMRT.IN':('Umieralność niemowląt','na 1000 żywych urodzeń','Demografia'),'SP.POP.65UP.TO.ZS':('Ludność w wieku 65+','% ludności','Demografia'),'SH.TBS.INCD':('Zapadalność na gruźlicę','na 100 000 osób','Profilaktyka'),'SH.STA.OWAD.ZS':('Nadwaga u dorosłych','% dorosłych','Otyłość'),'SH.DYN.NCOM.ZS':('Ryzyko zgonu w wieku 30–70 lat z powodu chorób sercowo-naczyniowych, nowotworów, cukrzycy lub przewlekłych chorób oddechowych','%','Kardiologia')})
# 3.0.1: nadwaga z Eurostat EU-SILC, nie z WDI.
IND.pop('SH.STA.OWAD.ZS')
EU=dict(zip('AT BE BG HR CY CZ DK EE FI FR DE EL HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split(),'AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split()))
def wdi(code,desc,now):
 name,unit,category=desc; rows=[]; page=1
 url=f'https://api.worldbank.org/v2/country/{";".join(COUNTRIES)}/indicator/{code}?format=json&source=2&date=2000:{datetime.date.today().year}&per_page=1000'
 while True:
  response=get(url+'&page='+str(page))
  if not isinstance(response,list) or len(response)!=2 or not isinstance(response[0],dict) or not isinstance(response[1],list): raise ValueError('Nieprawidłowa odpowiedź WDI: '+str(response)[:160])
  meta,data=response; updated=datetime.date.fromisoformat(meta['lastupdated']).isoformat()
  for r in data or []:
   v=r['value']; c=r['countryiso3code']; y=r['date']
   if v is None or c not in COUNTRIES: continue
   if not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 or not y.isdigit(): raise ValueError('Nieprawidłowy rekord')
   rows.append(dict(code=code,name=name,unit=unit,category=category,country=COUNTRIES[c],year=int(y),value=v,source='Bank Światowy — WDI',url=f'https://data.worldbank.org/indicator/{code}',updated=updated,fetched=now,flag='',method='Roczna seria WDI; definicja i metodologia w źródle. Aktualizacja dotyczy zbioru WDI.'))
  if page>=int(meta['pages']): break
  page+=1
 return rows

REGIONS={'PL21':'Małopolskie','PL22':'Śląskie','PL41':'Wielkopolskie','PL42':'Zachodniopomorskie','PL43':'Lubuskie','PL51':'Dolnośląskie','PL52':'Opolskie','PL61':'Kujawsko-pomorskie','PL62':'Warmińsko-mazurskie','PL63':'Pomorskie','PL71':'Łódzkie','PL72':'Świętokrzyskie','PL81':'Lubelskie','PL82':'Podkarpackie','PL84':'Podlaskie','PL91':'Warszawski stołeczny','PL92':'Mazowiecki regionalny'}
def euro(now,dataset='demo_mlexpec',filters=None,geo=None,name='Oczekiwana długość życia przy urodzeniu — Eurostat',unit='lata',category='Demografia',series_code=None):
 filters=filters or {'sex':'T','age':'Y_LT1','freq':'A','unit':'YR'}; geo=geo or {k:COUNTRIES[v] for k,v in EU.items()}
 params=[('lang','EN'),('sinceTimePeriod','2000')]+list(filters.items())+[('geo',g) for g in geo]
 url='https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/'+dataset+'?'+urllib.parse.urlencode(params)
 d=get(url); updated=d['updated']; datetime.datetime.fromisoformat(updated)
 dims=d['id']; sizes=d['size']; labels=[]
 for dim,n in zip(dims,sizes):
  idx=d['dimension'][dim]['category']['index']; labels.append(idx if isinstance(idx,list) else [k for k,v in sorted(idx.items(),key=lambda x:x[1])]); assert len(labels[-1])==n
 for dim,expected in filters.items():
  if dim not in dims or labels[dims.index(dim)]!=[expected]: raise ValueError('Nieoczekiwany wymiar '+dim)
 if any(n!=1 for dim,n in zip(dims,sizes) if dim not in ('geo','time')): raise ValueError('Niejednoznaczna seria')
 values=d['value']; flags=d.get('status',{}); rows=[]
 for i,coords in enumerate(itertools.product(*labels)):
  v=values.get(str(i)) if isinstance(values,dict) else values[i]; a=dict(zip(dims,coords))
  if v is None or a['geo'] not in geo: continue
  if not isinstance(v,(int,float)) or not math.isfinite(v) or v<0: raise ValueError('Nieprawidłowa wartość')
  flag=flags.get(str(i),'') if isinstance(flags,dict) else (flags[i] or '' if i<len(flags) else '')
  rows.append(dict(code=series_code or 'ESTAT:'+dataset,name=name,unit=unit,category=category,country=geo[a['geo']],year=int(a['time']),value=v,source='Eurostat',url=url,updated=updated,fetched=now,flag=flag,method=('Eurostat EU-SILC; BMI na podstawie deklaracji respondentów; ' if dataset=='ilc_hch10' else 'Eurostat; ')+'filtry: '+', '.join(k+'='+v for k,v in filters.items())+'; flagi jakości zachowane. Geografia: '+('NUTS 2' if dataset=='demo_r_mlifexp' else 'kraje')))
 return rows

def gus_population(now, level):
 # BDL: ludność ogółem, zmienna 72305; poziomy nie są mieszane.
 base='https://bdl.stat.gov.pl/api/v1/'
 meta=get(base+'variables/72305?format=json&lang=pl')
 if str(meta.get('id'))!='72305' or meta.get('subjectId')!='P2137':
  raise ValueError('Nieoczekiwane metadane zmiennej GUS 72305')
 # 4.0.1: lastUpdate należy do danych lub tematu, nie musi być w zmiennej.
 subject=get(base+'subjects/P2137?format=json&lang=pl')
 if subject.get('id')!='P2137': raise ValueError('Nieoczekiwany temat GUS')
 subject_update=subject.get('lastUpdate')
 def source_date(payload):
  for raw,scope in [(payload.get('lastUpdate'),'zbioru danych'),(subject_update,'tematu P2137')]:
   if not isinstance(raw,str): continue
   try:
    date=datetime.date.fromisoformat(raw[:10])
    if date<=datetime.date.fromisoformat(now[:10]): return date.isoformat(),scope
   except ValueError: pass
  raise ValueError('BDL: brak poprawnej daty lastUpdate danych i tematu P2137')
 label={2:'województwa',5:'powiaty'}[level]
 url=base+'data/by-variable/72305?'+urllib.parse.urlencode([('format','json'),('lang','pl'),('unit-level',level),('page-size',100)]+[('year',y) for y in range(2015,datetime.date.today().year+1)])
 rows=[]; seen=set(); page=0; total=0
 while True:
  if page>=20: raise ValueError('Przekroczono limit stron BDL')
  time.sleep(0.35)
  payload=get(url+'&page='+str(page)); items=payload['results']
  if not items: break
  updated,scope=source_date(payload)
  for area in items:
   ident=str(area['id']); name=str(area['name']).strip()
   if not name or not ident or ident in seen: raise ValueError('Nieprawidłowa lub powtórzona jednostka BDL')
   seen.add(ident)
   for obs in area['values']:
    v=obs.get('val'); attr=str(obs.get('attrId',''))
    if attr!='1' or v is None: continue
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0: raise ValueError('Nieprawidłowa liczba ludności')
    rows.append(dict(code=f'GUS:72305:L{level}',name=f'Ludność ogółem — {label}',unit='osoby',category='Demografia',country=name+' ['+ident+']',year=int(obs['year']),value=v,source='GUS',url=url,updated=updated,fetched=now,flag='BDL attrId=1',method='GUS BDL, zmienna 72305, ludność ogółem wg grup wieku i płci, stan na 31 XII; poziom '+str(level)+'; tylko obserwacje z atrybutem 1; CC BY 4.0. Data aktualizacji '+scope+'.'))
  total=int(payload['totalRecords'])
  if len(seen)>=total: break
  page+=1
 if len(seen)!=total: raise ValueError('Niepełna paginacja BDL')
 print('GUS',level,'jednostki:',len(seen),'obserwacje:',len(rows),flush=True)
 return rows

def main():
 now=datetime.datetime.now(datetime.timezone.utc).isoformat(); rows=[]; logs=[]
 def run(code,fn):
  try:
   part=fn(); assert part,'Brak obserwacji'; assert len({(r['code'],r['country'],r['year']) for r in part})==len(part),'Duplikaty'; rows.extend(part); logs.append(dict(code=code,status='OK',count=len(part),message='')); print(code,len(part),flush=True)
  except Exception as e:
   logs.append(dict(code=code,status='BŁĄD',count=0,message=str(e)[:250])); print(code,'BŁĄD',str(e),flush=True)
 for code,desc in IND.items(): run(code,lambda: wdi(code,desc,now))
 run('ESTAT:demo_mlexpec',lambda:euro(now))
 run('ESTAT:demo_r_mlifexp',lambda:euro(now,'demo_r_mlifexp',geo=REGIONS,name='Długość życia przy urodzeniu — regiony Polski NUTS 2'))
 run('ESTAT:hlth_cd_asdr2',lambda:euro(now,'hlth_cd_asdr2',{'sex':'T','freq':'A','unit':'RT','age':'TOTAL','icd10':'C'},name='Zgony z powodu nowotworów złośliwych — standaryzowane',unit='na 100 000 osób',category='Onkologia'))
 for bmi,name in [('BMI_GE25','Nadwaga łącznie z otyłością (BMI ≥ 25), osoby 18+ — EU-SILC'),('BMI_GE30','Otyłość (BMI ≥ 30), osoby 18+ — EU-SILC')]:
  code='ESTAT:ilc_hch10:'+bmi
  run(code,lambda: euro(now,'ilc_hch10',{'sex':'T','freq':'A','unit':'PC','age':'Y_GE18','isced11':'TOTAL','bmi':bmi},name=name,unit='%',category='Otyłość',series_code=code))
 for level in (2,5): run(f'GUS:72305:L{level}',lambda: gus_population(now,level))
 if any(x['status']!='OK' for x in logs[:7]): raise RuntimeError('Import podstawowy niepełny; zachowano poprzednią publikację')
 rows.sort(key=lambda r:(r['code'],r['country'],r['year']))
 reports=[]
 for code in sorted({r['code'] for r in rows}):
  group=[r for r in rows if r['code']==code]
  for year in sorted({r['year'] for r in group},reverse=True):
   a=sorted((r for r in group if r['year']==year),key=lambda r:r['value']); lo,hi=a[0],a[-1]
   reports.append(dict(code=code,name=hi['name'],year=year,count=len(a),minimum=lo,maximum=hi,median=statistics.median(r['value'] for r in a),generated=now))
 (OUT/'data.json').write_text(json.dumps(dict(fetched=now,rows=rows,logs=logs,reports=reports),ensure_ascii=False),encoding='utf-8')
 with (OUT/'data.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print('Pobrano',len(rows),'obserwacji')
if __name__=='__main__': main()
