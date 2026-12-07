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

# 4.0.2 — NFZ JGP, pilot. Dokumentacja: https://api.nfz.gov.pl/app-stat-api-jgp/
NFZ_BASE='https://api.nfz.gov.pl/app-stat-api-jgp/'
NFZ_PRODUCTS={'5.51.01.0001045':'A45','5.51.01.0001048':'A48','5.51.01.0001049':'A49','5.51.01.0010034':'K34'}
NFZ_FIELDS={'number-of-hospitalizations':('Liczba hospitalizacji','hospitalizacje'),'number-of-patients':('Liczba pacjentów','osoby'),'duration-of-hospitalization-mediana':('Mediana czasu hospitalizacji','dni')}

# 4.0.3: transport HTTP odrębny od pozostałych adapterów.
import urllib.error

class NFZUnclearResponse(ValueError):
 pass

def nfz_request(resource, params):
 url=NFZ_BASE+resource+'?'+urllib.parse.urlencode({'api-version':'1.1',**params})
 last=None
 for attempt in range(3):
  time.sleep(0.35)
  req=urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Mozilla/5.0','Accept-Encoding':'identity'})
  try:
   with urllib.request.urlopen(req,timeout=60) as response:
    final=response.geturl(); status=response.status; ct=response.headers.get('Content-Type','brak')
    body=response.read(12*1024*1024+1)
   if len(body)>12*1024*1024: raise ValueError('NFZ: odpowiedź przekracza limit')
   if urllib.parse.urlsplit(final).hostname!='api.nfz.gov.pl': raise ValueError('NFZ: przekierowanie poza host API: '+final)
   try: payload=json.loads(body)
   except (ValueError,UnicodeError):
    kind='HTML' if body.lstrip().startswith(b'<') else ('pusta' if not body.strip() else 'nie-JSON')
    raise ValueError(f'NFZ HTTP {status}; {kind}; Content-Type={ct}; URL={final}; bytes={len(body)}')
   if not isinstance(payload,dict): raise ValueError('NFZ: odpowiedź JSON nie jest obiektem')
   if payload.get('errors'): raise ValueError('NFZ: '+str(payload['errors']))
   if not isinstance(payload.get('data'),(list,dict)): raise NFZUnclearResponse('NFZ: brak poprawnej sekcji data; '+url+'; BODY='+json.dumps(payload,ensure_ascii=False)[:2000])
   data=payload['data']; return payload,data if isinstance(data,list) else [data],url
  except urllib.error.HTTPError as e:
   detail=e.read(65536).decode('utf-8','replace')
   last=RuntimeError(f'NFZ HTTP {e.code}; Content-Type={e.headers.get("Content-Type")}; URL={e.geturl()}; BODY={detail}')
   if e.code not in (429,500,502,503,504): raise last from e
   retry=e.headers.get('Retry-After','')
   time.sleep(min(60,int(retry)) if retry.isdigit() else 2**attempt)
  except (urllib.error.URLError,TimeoutError) as e:
   last=RuntimeError('NFZ: błąd połączenia: '+str(e)); time.sleep(2**attempt)
 raise last

def nfz_date(payload,now):
 raw=payload.get('meta',{}).get('date-modified')
 if not isinstance(raw,str): raise ValueError('NFZ: brak meta.date-modified; nie zastępuję datą pobrania')
 date=datetime.date.fromisoformat(raw[:10])
 if date>datetime.date.fromisoformat(now[:10]): raise ValueError('NFZ: przyszła data modyfikacji')
 return raw

# 4.0.5: parametry i struktura potwierdzone w diagnostyce na Macu.
# Pilot: rok 2023. Pozostale lata dopiero po weryfikacji importu na Actions.
NFZ_YEARS=(2023,)

def nfz_name(product):
 _,items,_=nfz_request('benefits',{'catalog':'1a','benefit':NFZ_PRODUCTS[product],'page':1,'limit':25,'format':'json'})
 matched=[x['name'] for x in items if isinstance(x,dict) and x.get('code')==product and isinstance(x.get('name'),str) and x['name'].strip()]
 if len(matched)!=1: raise ValueError('NFZ: brak jednoznacznej nazwy produktu '+product)
 return matched[0]

def nfz_index(product,name,year):
 _,items,_=nfz_request('index-of-tables',{'catalog':'1a','name':name,'year':year,'format':'json'})
 if len(items)!=1 or items[0].get('type')!='index-of-tables': raise ValueError('NFZ: niejednoznaczny indeks')
 a=items[0]['attributes']
 if a.get('product-code')!=product or a.get('product-name')!=name: raise ValueError('NFZ: niezgodny produkt w indeksie')
 years=[y for y in a['years'] if y.get('year')==year]
 if len(years)!=1: raise ValueError('NFZ: brak jednoznacznego roku w indeksie')
 return years[0]

def nfz_decode(payload, product, year, now, url, expected_id):
 updated=nfz_date(payload,now); data=payload['data']; data=data if isinstance(data,list) else [data]
 if len(data)!=1: raise ValueError('NFZ: niejednoznaczna tabela')
 obj=data[0]; a=obj['attributes']
 if obj.get('type')!='basic-data': raise ValueError('NFZ: niezgodny typ tabeli')
 if str(obj.get('id'))!=str(expected_id) or str(a.get('code'))!=product or int(a['year'])!=year:
  raise ValueError('NFZ: niezgodny identyfikator, produkt lub rok')
 name=str(a['name']).strip()
 if not name: raise ValueError('NFZ: brak nazwy świadczenia')
 if payload.get('links',{}).get('next') or payload.get('meta',{}).get('count')!=1: raise ValueError('NFZ: oczekiwano jednego rekordu krajowego')
 # Tylko krajowy wiersz ogółem. Nie sumujemy oddziałów ani typów szpitali.
 totals=[v for v in a['data'] if v.get('branch') in (None,'') and v.get('hospital-types') in (None,'')]
 if len(totals)!=1: raise ValueError('NFZ: brak jednoznacznego wiersza krajowego')
 rows=[]
 for field,(label,unit) in NFZ_FIELDS.items():
  v=totals[0].get(field)
  if v is None: continue
  if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0: raise ValueError('NFZ: nieprawidłowa wartość '+field)
  if field in ('number-of-hospitalizations','number-of-patients') and int(v)!=v: raise ValueError('NFZ: liczba niecałkowita')
  rows.append(dict(code='NFZ:JGP:'+product+':'+field,name='NFZ '+NFZ_PRODUCTS[product]+' — '+label,unit=unit,category='System ochrony zdrowia',country='Polska',year=year,value=v,source='NFZ',url=url,updated=updated,fetched=now,flag='',method='Źródło: https://api.nfz.gov.pl/ ; JGP '+product+' — '+name+'; pełny rok, krajowy wiersz ogółem; wartości bez zmian. Data modyfikacji zasobu deklarowana przez API: meta.date-modified; nie jest to potwierdzenie daty zmiany samych wartości. Nie jest to liczba wszystkich zachorowań ani wszystkich hospitalizacji w Polsce.'))
 return rows

def nfz_product(now,product):
 import uuid
 name=nfz_name(product); rows=[]
 for year in NFZ_YEARS:
  if year>=int(now[:4]): continue
  y=nfz_index(product,name,year)
  candidates=[t for t in y.get('tables',[]) if t.get('type')=='general-data']
  if len(candidates)!=1: raise ValueError('NFZ: brak jednoznacznej tabeli general-data dla '+str(year))
  ident=str(uuid.UUID(candidates[0]['id']))
  payload,_,url=nfz_request('basic-data/'+ident,{'branch':'false','hospitalType':'false','format':'json','page':1,'limit':25})
  if payload['data']['attributes'].get('name')!=name: raise ValueError('NFZ: niezgodna nazwa w danych ogolnych')
  part=nfz_decode(payload,product,year,now,url,ident)
  if not part: raise ValueError('NFZ: brak wartosci')
  rows.extend(part)
 if not rows: raise ValueError('NFZ: brak obserwacji')
 return rows

# 4.1: discovery from official dictionary, bounded annual queries.
# 4.1.1: jawne kody JGP, bez automatycznego wyboru przypadkowej grupy.
NFZ_SEARCHES=('E10','E11','E53','E53G','E54','J08','D28')
NFZ_MIN_YEAR=2015
NFZ_BRANCHES=dict(zip([f'{i:02}' for i in range(1,17)],['Dolnośląski','Kujawsko-Pomorski','Lubelski','Lubuski','Łódzki','Małopolski','Mazowiecki','Opolski','Podkarpacki','Podlaski','Pomorski','Śląski','Świętokrzyski','Warmińsko-Mazurski','Wielkopolski','Zachodniopomorski']))

def nfz_discover():
 import re
 products=dict(NFZ_PRODUCTS); issues=[]
 for term in NFZ_SEARCHES:
  try:
   matches=set(); page=1
   while True:
    payload,items,_=nfz_request('benefits',{'catalog':'1a','benefit':term,'page':page,'limit':25,'format':'json'})
    for item in items:
     code=item.get('code',''); name=item.get('name','')
     m=re.match(r'^([A-Z][0-9]{2}[A-Z]?)\s',name) if isinstance(name,str) else None
     if m and m.group(1)==term and isinstance(code,str) and re.fullmatch(r'5\.51\.01\.\d{7}',code):
      matches.add(code)
    if not payload.get('links',{}).get('next'): break
    page+=1
    if page>20: raise ValueError('Limit stron słownika')
   if not matches:
    issues.append((term,'BRAK','Brak dokładnego kodu w odpowiedzi słownika')); continue
   if len(matches)!=1: raise ValueError('Niejednoznaczny kod JGP: '+str(sorted(matches)))
   code=next(iter(matches))
   if code in products and products[code]!=term: raise ValueError('Konflikt kodów JGP')
   products[code]=term
   print('NFZ słownik',term,code,flush=True)
  except NFZUnclearResponse as e: issues.append((term,'NIEZWERYFIKOWANE',str(e)))
  except Exception as e: issues.append((term,'BŁĄD',str(e)))
 return products,issues

def nfz_extended_decode(payload,product,year,now,url,ident,regional,name):
 if not regional:
  rows=nfz_decode(payload,product,year,now,url,ident)
  if payload['data']['attributes'].get('name')!=name: raise ValueError('Niezgodna nazwa')
  return rows
 obj=payload['data']; a=obj['attributes']; updated=nfz_date(payload,now)
 if obj.get('type')!='basic-data' or obj.get('id')!=ident or a.get('code')!=product or a.get('year')!=year or a.get('name')!=name: raise ValueError('Niezgodna tabela OW')
 if payload.get('links',{}).get('next') or payload.get('meta',{}).get('count')!=len(a['data']): raise ValueError('Niepełna odpowiedź OW')
 rows=[]; seen=set()
 for v in a['data']:
  branch=v.get('branch')
  if branch not in NFZ_BRANCHES or v.get('hospital-types') not in (None,'') or branch in seen: raise ValueError('Nieznany lub powtórzony OW / typ szpitala')
  seen.add(branch)
  for field,(label,unit) in NFZ_FIELDS.items():
   value=v.get(field)
   if value is None: continue
   if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0 or (field.startswith('number-') and int(value)!=value): raise ValueError('Nieprawidłowa wartość OW')
   rows.append(dict(code='NFZ:JGP:'+product+':'+field+':OW',name='NFZ '+NFZ_PRODUCTS[product]+' — '+label+' (oddziały NFZ)',unit=unit,category='System ochrony zdrowia',country='OW NFZ '+NFZ_BRANCHES[branch]+' ['+branch+']',year=year,value=value,source='NFZ',url=url,updated=updated,fetched=now,flag='OW NFZ '+branch,method='NFZ JGP '+product+' — '+name+'; pełny rok; oddział wojewódzki NFZ, nie miejsce zamieszkania pacjenta; bez sumowania. Data modyfikacji zasobu: meta.date-modified.'))
 if not rows: raise ValueError('Brak wartości OW')
 return rows

def nfz_extended(now,product):
 import uuid
 name=nfz_name(product); rows=[]; issues=[]
 for year in range(NFZ_MIN_YEAR,int(now[:4])):
  try:
   _,items,_=nfz_request('index-of-tables',{'catalog':'1a','name':name,'year':year,'format':'json'})
   if len(items)!=1 or items[0].get('type')!='index-of-tables': raise ValueError('Niejednoznaczny indeks')
   a=items[0]['attributes']
   if a.get('product-code')!=product or a.get('product-name')!=name: raise ValueError('Niezgodny produkt')
   ys=[y for y in a['years'] if y.get('year')==year]
   if not ys:
    issues.append((year,'indeks','BRAK','Brak roku w indeksie')); continue
   if len(ys)!=1: raise ValueError('Powtórzony rok')
   tables=[t for t in (ys[0].get('tables') or []) if t.get('type')=='general-data']
   if not tables:
    issues.append((year,'indeks','BRAK','Brak tabeli całorocznej')); continue
   if len(tables)!=1: raise ValueError('Niejednoznaczna tabela')
   ident=str(uuid.UUID(tables[0]['id']))
  except NFZUnclearResponse as e:
   issues.append((year,'indeks','NIEZWERYFIKOWANE',str(e))); continue
  except Exception as e:
   issues.append((year,'indeks','BŁĄD',str(e))); continue
  for regional in (False,True):
   scope='OW' if regional else 'PL'
   try:
    payload,_,url=nfz_request('basic-data/'+ident,{'branch':str(regional).lower(),'hospitalType':'false','format':'json','page':1,'limit':25})
    part=nfz_extended_decode(payload,product,year,now,url,ident,regional,name)
    if not part: raise ValueError('Brak wartości')
    rows.extend(part)
    print('NFZ',product,year,scope,len(part),flush=True)
   except Exception as e: issues.append((year,scope,'BŁĄD',str(e)))
 return rows,issues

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
 # Discovery failures and individual year/scope failures are visible in logs.
 products,discovery_issues=nfz_discover()
 NFZ_PRODUCTS.update(products)
 for term,status,message in discovery_issues:
  logs.append(dict(code='NFZ:DISCOVERY:'+term,status=status,count=0,message=message))
 for product in products:
  try:
   nfz_rows,issues=nfz_extended(now,product)
  except Exception as exc:
   nfz_rows=[]; issues=[('ALL','indeks','BŁĄD',str(exc))]
  for year,scope,status,message in issues:
   logs.append(dict(code=f'NFZ:CHECK:{product}:{year}:{scope}',status=status,count=0,message=message))
  # Keep the pilot as a fallback if historical discovery failed for 2023.
  if product in ('5.51.01.0001045','5.51.01.0001048','5.51.01.0001049') and not any(r['year']==2023 and r['country']=='Polska' for r in nfz_rows):
   try: nfz_rows.extend(nfz_product(now,product))
   except Exception as exc: logs.append(dict(code='NFZ:PILOT:'+product,status='BŁĄD',count=0,message=str(exc)))
  for field in NFZ_FIELDS:
   for suffix in ('',':OW'):
    code='NFZ:JGP:'+product+':'+field+suffix
    part=[r for r in nfz_rows if r['code']==code]
    if part: run(code,lambda part=part:part)
    else: logs.append(dict(code=code,status='NIEZWERYFIKOWANE',count=0,message='Brak potwierdzonych obserwacji; sprawdź wpisy NFZ:CHECK'))
 # Fail closed if previously working baseline is absent; no incomplete deployment.
 required=set(IND)|{'ESTAT:demo_mlexpec','ESTAT:demo_r_mlifexp','ESTAT:hlth_cd_asdr2','ESTAT:ilc_hch10:BMI_GE25','ESTAT:ilc_hch10:BMI_GE30','GUS:72305:L2','GUS:72305:L5'}
 if not required.issubset({r['code'] for r in rows}): raise RuntimeError('Brak bazowej serii WDI/Eurostat/GUS')
 for product in ('5.51.01.0001045','5.51.01.0001048','5.51.01.0001049'):
  for field in NFZ_FIELDS:
   if not any(r['code']=='NFZ:JGP:'+product+':'+field and r['year']==2023 and r['country']=='Polska' for r in rows): raise RuntimeError('Brak danych pilota NFZ 2023: '+product+' '+field)
 # 4.1.1: nie publikuj przy utracie wcześniej potwierdzonego pokrycia NFZ.
 actual={(r['code'],r['country'],r['year']) for r in rows}
 for product,start in [('5.51.01.0001045',2015),('5.51.01.0001048',2015),('5.51.01.0001049',2015),('5.51.01.0010034',2020)]:
  for year in range(start,2025):
   for field in NFZ_FIELDS:
    code='NFZ:JGP:'+product+':'+field
    expected=[(code,'Polska',year)]+[(code+':OW','OW NFZ '+name+' ['+branch+']',year) for branch,name in NFZ_BRANCHES.items()]
    if not set(expected).issubset(actual): raise RuntimeError('Utrata pokrycia NFZ 4.1: '+code+' '+str(year))
 if any(x['status']!='OK' for x in logs[:7]): raise RuntimeError('Import podstawowy niepełny; zachowano poprzednią publikację')
 rows.sort(key=lambda r:(r['code'],r['country'],r['year']))
 reports=[]
 for code in sorted({r['code'] for r in rows if r['source']!='NFZ'}):
  group=[r for r in rows if r['code']==code]
  for year in sorted({r['year'] for r in group},reverse=True):
   a=sorted((r for r in group if r['year']==year),key=lambda r:r['value']); lo,hi=a[0],a[-1]
   reports.append(dict(code=code,name=hi['name'],year=year,count=len(a),minimum=lo,maximum=hi,median=statistics.median(r['value'] for r in a),generated=now))
 (OUT/'data.json').write_text(json.dumps(dict(fetched=now,rows=rows,logs=logs,reports=reports),ensure_ascii=False),encoding='utf-8')
 with (OUT/'data.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print('Pobrano',len(rows),'obserwacji')
if __name__=='__main__': main()
