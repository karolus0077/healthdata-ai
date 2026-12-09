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
import urllib.error,re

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

# 4.1.2: ograniczona tolerancja oznaczenia przypisu, nie zmiana nazwy źródłowej.
NFZ_NOTE_PRODUCTS={'5.51.01.0005010','5.51.01.0005011','5.51.01.0009008'}

def nfz_compare_name(expected, actual, product):
 import unicodedata
 if not isinstance(expected,str) or not isinstance(actual,str) or not expected.strip() or not actual.strip():
  raise ValueError('NFZ: brak poprawnej nazwy')
 def normalized(s):
  s=' '.join(unicodedata.normalize('NFC',s).split())
  if product in NFZ_NOTE_PRODUCTS: s=s.rstrip('*').rstrip()
  return s
 if normalized(expected)!=normalized(actual):
  raise ValueError(f'NFZ: niezgodna nazwa; słownik={expected!r}; tabela={actual!r}; produkt={product}')
 if expected!=actual: print(f'NFZ: różnica typograficzna {product}: {expected!r} -> {actual!r}',flush=True)

def nfz_check_table(payload, product, year, ident, name):
 obj=payload['data']; a=obj['attributes']
 for field,actual,expected in [('type',obj.get('type'),'basic-data'),('id',obj.get('id'),ident),('code',a.get('code'),product),('year',a.get('year'),year)]:
  if actual!=expected: raise ValueError(f'NFZ: niezgodne {field}: {actual!r} != {expected!r}')
 nfz_compare_name(name,a.get('name'),product)
 return a

def nfz_extended_decode(payload,product,year,now,url,ident,regional,name):
 a=nfz_check_table(payload,product,year,ident,name)
 if not regional:
  return nfz_decode(payload,product,year,now,url,ident)
 updated=nfz_date(payload,now); name=a['name']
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
   if a.get('product-code')!=product: raise ValueError('Niezgodny produkt: '+repr(a.get('product-code')))
   nfz_compare_name(name,a.get('product-name'),product)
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

# 4.1.2: manifest kluczy i jednostek z potwierdzonego ZIP 4.1.1 (nie wartości).
# Base64 + zlib służy wyłącznie do kompresji manifestu.
BASELINE_412 = (
 'eNq0vc2OXOeZZnsrQgE9Kxi13h37b6hfS7alFswyjO7GGYSpRCrNZCYRzAQhjo6JvoQz8bmNnvaszRs5V3Lc6GYrQkUDld+z3pll'
 '4FkZsXOt/W2S+fNf/ss/fXa8e/HJ+//3zc3x4f7NT5/8f//3//PJH7/45p/++Z+eff2rL/7Td7/69j/+/l///l+fPr5+OB1vb47/'
 '9M/1L//yL//8T3fHT/j7//jk/X//6c1Pz3/85PF0/8Pbq/f/9Z/+r38ehNIBrQ7o1AE9dEDnDujSAV07oFsHdG+A0lEUHUXRURQd'
 'RdFRFB1F0VEUHUXRURQdRVVHUdVRVHUUVR1FlVlUw6NEw4NEw2NEw0NEwyNEwwNEw+NDw8NDw6NDw4NDw2NDw0NDwyNDwwNDw+NC'
 'w8NCw6NCw4NCw2NCw0NCwyNCwwNCw+NBw8OB+2jw2dXttftkcEZEJ5ZOnHSi/5mZdeKiE1eduOnE3SaiN4PeDHoz6M2gN4PeDHoz'
 '6M2gN4PeTOnNlN5M6c2U3oz2BPD4/t31Uf7rgUsoHdDqgE4d0JZP1NwBXTqgawd064DuDVA6iqKjKDqKoqMoOoqioyg6iqKjKDqK'
 'oqOo6iiqOoqqjqKqoyjrYeLzH+9Pb47P/6w+TFxC6YBWB3TqgLZ8ouYO6NIBXTugWwd0b4DSURQdRdFRFB1F0VEUHUXRURQdRdFR'
 'FB1FVUdR1VFUdRRVHUVpDxM/vTqpzxEfeMi8knmTzLM/H7PMW2TeKvM2mbe7POQ+kPtA7gO5D+Q+kPtA7gO5D+Q+kPsouY+S+yi5'
 'j5L70M7zt1fPf/xJPdF/JqITSydOOtH/zMw6cdGJq07cdOJuE9GbQW8GvRn0ZtCbQW8GvRn0ZtCbQW+m9GZKb6b0ZkpvxnoC+OJ4'
 '536dwc9AbGDZwMkG6p+U2QYuNnC1gZsN3GUgdinYpWCXgl0KdinYpWCXgl0KdinYpZRdStmllF1K2aVYB/2Xrx/u5aP+HImPLB85'
 '+ciGT8/sIxcfufrIzUfuOhK/Hvx68OvBrwe/Hvx68OvBrwe/Hvx6yq+n/HrKr6f8eqxHg69u7m6Pdz+4DweXUDqg1QGdOqAtn6i5'
 'A7p0QNcO6NYB3RugdBRFR1F0FEVHUXQURUdRdBRFR1F0FEVHUdVRVHUUVR1FVUdR2sPE6Xgnf7fBORIfWT5y8pENn57ZRy4+cvWR'
 'm4/cdSR+Pfj14NeDXw9+Pfj14NeDXw9+Pfj1lF9P+fWUX0/59ViPBr8+XclPBmdEdGLpxEkn+p+ZWScuOnHViZtO3G0iejPozaA3'
 'g94MejPozaA3g94MejPozZTeTOnNlN5M6c1YTwBf37x++8r+isNLKB3Q6oBOHdCWT9TcAV06oGsHdOuA7g1QOoqioyg6iqKjKDqK'
 'oqMoOoqioyg6iqKjqOooqjqKqo6iqqMo7WHi3v+qhQsmDcxqYE4NzI7P0dzAXBqYawNza2DuPpOGjmjoiIaOaOiIho5o6IiGjmjo'
 'iIaOaOioGjqqho6qoaNq6Mh6Zvjm5D8zXDBpYFYDc2pgdnyO5gbm0sBcG5hbA3P3mTR0RENHNHREQ0c0dERDRzR0RENHNHREQ0fV'
 '0FE1dFQNHVVDR9Yzw2+Or+zvnDxH4iPLR04+suHTM/vIxUeuPnLzkbuOxK8Hvx78evDrwa8Hvx78evDrwa8Hv57y6ym/nvLrKb8e'
 '69Hgt8e74w/qk8EZEZ1YOnHSif5nZtaJi05cdeKmE3ebiN4MejPozaA3g94MejPozaA3g94MejOlN1N6M6U3U3oz1hPA724e3qgP'
 'AD8DsYFlAycbqH9SZhu42MDVBm42cJeB2KVgl4JdCnYp2KVgl4JdCnYp2KVgl1J2KWWXUnYpZZeiHfSPL15fvfzT4+laPe0vqbRQ'
 'q4U6tVB7PltzC3Vpoa4t1K2FundQaWmLlrZoaYuWtmhpi5a2aGmLlrZoaYuWtqqlrWppq1raqpa2rKeMb4+3D+pfJ/wMxAaWDZxs'
 'oP5JmW3gYgNXG7jZwF0GYpeCXQp2KdilYJeCXQp2KdilYJeCXUrZpZRdStmllF2KddB/d3P18rn6mxfPiOjE0omTTvQ/M7NOXHTi'
 'qhM3nbjbRPRm0JtBbwa9GfRm0JtBbwa9GfRm0JspvZnSmym9mdKb0Z4A7k9vrq7d7yu4YNLArAbm1MDs+BzNDcylgbk2MLcG5u4z'
 'aeiIho5o6IiGjmjoiIaOaOiIho5o6IiGjqqho2roqBo6qoaOrGeG7+9vX79QnxjOiOjE0omTTvQ/M7NOXHTiqhM3nbjbRPRm0JtB'
 'bwa9GfRm0JtBbwa9GfRm0JspvZnSmym9mdKb8Z4ATg+P18fbG/kp4IJKC7VaqFMLteezNbdQlxbq2kLdWqh7B5WWtmhpi5a2aGmL'
 'lrZoaYuWtmhpi5a2aGmrWtqqlraqpa1qact6yvj948tH+UcenSPxkeUjJx/Z8OmZfeTiI1cfufnIXUfi14NfD349+PXg14NfD349'
 '+PXg14NfT/n1lF9P+fWUX4/1aPDs7Zvjn58fT+7TwS+otFCrhTq1UHs+W3MLdWmhri3UrYW6d1BpaYuWtmhpi5a2aGmLlrZoaYuW'
 'tmhpi5a2qqWtammrWtqqlrbEpwz7d0WfI/GR5SMnH9nw6Zl95OIjVx+5+chdR+LXg18Pfj349eDXg18Pfj349eDXg19P+fWUX0/5'
 '9ZRfj/Zo8P7d/Zuj/XBwAaUDWh3QqQPa8omaO6BLB3TtgG4d0L0BSkdRdBRFR1F0FEVHUXQURUdRdBRFR1F0FFUdRVVHUdVRVHUU'
 'pT5MXMlf6nAJpQNaHdCpA9ryiZo7oEsHdO2Abh3QvQFKR1F0FEVHUXQURUdRdBRFR1F0FEVHUXQUVR1FVUdR1VFUdRRlPUz84dmn'
 '5mPEBxwurlzc5OLkT8Xs4hYXt7q4zcXtKg63CtwqcKvArQK3CtwqcKvArQK3Ctwqyq2i3CrKraLcKrRj+8XpeHOn/g3AORIfWT5y'
 '8pENn57ZRy4+cvWRm4/cdSR+Pfj14NeDXw9+Pfj14NeDXw9+Pfj1lF9P+fWUX0/59ViPBn+8ubp9cfzks9NPD0f5Hwk+hqYPXX3o'
 'qQ/d+Gmc+9BLH3rtQ2996L0NTV+N9NVIX4301UhfjfTVSF+N9NVIX4301Vh9NVZfjdVXY/XVqD3i/O2v1yf1F1GcEdGJpRMnneh/'
 'ZmaduOjEVSduOnG3iejNoDeD3gx6M+jNoDeD3gx6M+jNoDdTejOlN1N6M6U3oz0BvH93//xH9xHgDImPLB85+ciGT8/sIxcfufrI'
 'zUfuOhK/Hvx68OvBrwe/Hvx68OvBrwe/Hvx6yq+n/HrKr6f8eqxHg/d/uX94o/6zxxkRnVg6cdKJ/mdm1omLTlx14qYTd5uI3gx6'
 'M+jNoDeD3gx6M+jNoDeD3gx6M6U3U3ozpTdTejPxE8B3n//Hb3/1n5/9/f/49PH1w+n8N078hwhACqgUMKWAQwqYU8CSAtYUsKWA'
 'PQSQmkhqIqmJpCaSmkhqIqmJpCaSmkhqYqUm1qiJ4T05vCOH9+Pwbhzei8M7cXgfDu/C4T04vAOH99/w7hvee8M7b3jfDe+64T03'
 'vOOG99vwbhvea8fvtJ9d3V6P32jP1tnHrmg9RetDtJ6j9RKt12i9Res9WRO5RuQakWtErhG5RuQakWtErhG5RuRaRa4N3VMf37+7'
 'PgbPr5eA+BVUCphSwCEFzClgSQFrCthSwB4CSE0kNZHURFITSU0kNZHURFITSU0kNbFSE0fuyp//eH+6+NG6GSB+BZUCphRwSAFz'
 'ClhSwJoCthSwhwBSE0lNJDWR1ERSE0lNJDWR1ERSE0lNrNTEobvyT69OwzfkD9vk41awnYLtIdjOwXYJtmuw3YLtPr4l8IrAKwKv'
 'CLwi8IrAKwKvCLwi8IrAqwq8GrpPvr06+zaGYJ197IrWU7Q+ROs5Wi/Reo3WW7TekzWRa0SuEblG5BqRa0SuEblG5BqRa0SuVeTa'
 'yD31i/MfezM+jj5yJeMpGR+S8ZyMl2S8JuMtGe/BmMQwEsNIDCMxjMQwEsNIDCMxjMQwEsMqMWzk7vnl64f74P55Pg8/emXzKZsf'
 'svmczZdsvmbzLZvv0ZzMOjLryKwjs47MOjLryKwjs47MOjLrKrNu5E771c3d7fHuh/F77SUgfgWVAqYUcEgBcwpYUsCaArYUsIcA'
 'UhNJTSQ1kdREUhNJTSQ1kdREUhNJTazUxKG78ul4F3w1wfk8/OiVzadsfsjmczZfsvmazbdsvkdzMuvIrCOzjsw6MuvIrCOzjsw6'
 'MuvIrKvMupE77a9PV8GN9mydfeyK1lO0PkTrOVov0XqN1lu03pM1kWtErhG5RuQakWtErhG5RuQakWtErlXk2sg99eub129fJf/+'
 'dQmIX0GlgCkFHFLAnAKWFLCmgC0F7CGA1ERSE0lNJDWR1ERSE0lNJDWR1ERSEys1ceiufJ/9Re/FPv34Fe6ncH8I93O4X8L9Gu63'
 'cL9ne0L/CP0j9I/QP0L/CP0j9I/QP0L/CP2r0L+R++83p+z+e7FPP36F+yncH8L9HO6XcL+G+y3c79me0D9C/wj9I/SP0D9C/wj9'
 'I/SP0D9C/yr0b+T++5vjq+Rrys7n4UevbD5l80M2n7P5ks3XbL5l8z2ak1lHZh2ZdWTWkVlHZh2ZdWTWkVlHZl1l1o3caX97vDv+'
 'MHyjPVtnH7ui9RStD9F6jtZLtF6j9Rat92RN5BqRa0SuEblG5BqRa0SuEblG5BqRaxW5NnJP/d3N2e8TGR9HH7mS8ZSMD8l4TsZL'
 'Ml6T8ZaM92BMYhiJYSSGkRhGYhiJYSSGkRhGYhiJYZUYNnT3fHzx+urlnx5P18O30EtC/hoqJkwx4RAT5piwxIQ1JmwxYU8JxE4S'
 'O0nsJLGTxE4SO0nsJLGTxE4SO1mxkyP36m+Ptw/DT7o/j6OPXMl4SsaHZDwn4yUZr8l4S8Z7MCYxjMQwEsNIDCMxjMQwEsNIDCMx'
 'jMSwSgwbuXt+d3P18vnwz/I6W2cfu6L1FK0P0XqO1ku0XqP1Fq33ZE3kGpFrRK4RuUbkGpFrRK4RuUbkGpFrFbk2dE+9P725Cn6T'
 'zcU+/fgV7qdwfwj3c7hfwv0a7rdwv2d7Qv8I/SP0j9A/Qv8I/SP0j9A/Qv8I/avQv5H77/f3t69fDN99z9bZx65oPUXrQ7Seo/US'
 'rddovUXrPVkTuUbkGpFrRK4RuUbkGpFrRK4RuUbkWkWujd1TTw+P18kvJ/8FIX8NFROmmHCICXNMWGLCGhO2mLCnBGIniZ0kdpLY'
 'SWIniZ0kdpLYSWIniZ2s2MmRe/XvH18+Bt+5cD4PP3pl8ymbH7L5nM2XbL5m8y2b79GczDoy68isI7OOzDoy68isI7OOzDoy6yqz'
 'buRO++ztm+Ofnye/XvcXhPw1VEyYYsIhJswxYYkJa0zYYsKeEoidJHaS2EliJ4mdJHaS2EliJ4mdJHayYicH79XJj248n4cfvbL5'
 'lM0P2XzO5ks2X7P5ls33aE5mHZl1ZNaRWUdmHZl1ZNaRWUdmHZl1lVk3dKd9/+4++u3ml4D4FVQKmFLAIQXMKWBJAWsK2FLAHgJI'
 'TSQ1kdREUhNJTSQ1kdREUhNJTSQ1sVITh+/KV8HfC18C4ldQKWBKAYcUMKeAJQWsKWBLAXsIIDWR1ERSE0lNJDWR1ERSE0lNJDWR'
 '1MRKTRy5K//h2aej9+MP0+Cj1vh0Gp8exqfz+HQZn67j0218ug9PGbeJcZsYt4lxmxi3iXGbGLeJcZsYt4lxm2rcpqE74ovT8eZu'
 '+Cn1fB5+9MrmUzY/ZPM5my/ZfM3mWzbfozmZdWTWkVlHZh2ZdWTWkVlHZh2ZdWTWVWbdyJ32jzdXty+On3x2+ukh+e07H8NIr6Yc'
 'zORgDg5mdjCLg1kdzOZgdgWDYzGOxTgW41iMYzGOxTgW41iMYzGOxeVYPHQy/O2v16fhnwpxts4+dkXrKVofovUcrZdovUbrLVrv'
 'yZrINSLXiFwjco3INSLXiFwjco3INSLXKnJt6J76/t398x/Hb6pn8/CjVzafsvkhm8/ZfMnmazbfsvkezcmsI7OOzDoy68isI7OO'
 'zDoy68isI7OuMutG7rTv/3If/PDzs3X2sStaT9H6EK3naL1E6zVab9F6T9ZErhG5RuQakWtErhG5RuQakWtErhG5VpFr/7576jff'
 'fvurb774/l///l+fPr5+OD3tZz/8w3X2sStaT9H6EK3naL1E6zVab9F6T9ZErhG5RuQakWtErhG5RuQakWtErhG5VpFr2T21Itcq'
 'cq2GXEvOguQkSM6B5BRIzoDkBEju/8ndP7n3J3f+5L6f3PWTe35yx0/u98ndPrnXJ3f65D6f3OWTe3xyh0/u78ndffDe/tnV7fXg'
 'rf1syvi0xqfT+DS4TPP4dBmfruPTbXy6D08Zt4lxmxi3iXGbGLeJcZsYt4lxmxi3iXGbatymGrepxm2qcZuefgt/fP/u+jj6gH65'
 'JlpXtJ6idXbV5mi9ROs1Wm/Rek/WRK4RuUbkGpFrRK4RuUbkGpFrRK4RuVaRaxW5VpFrFbn25NPg8x/vT0/8WRz/cE20rmg9Revs'
 'qs3ReonWa7TeovWerIlcI3KNyDUi14hcI3KNyDUi14hcI3KtItcqcq0i1ypy7emnwU+vTmMHwYcho8MaHU6jw+GLM48Ol9HhOjrc'
 'Rof74JBRcxg1h1FzGDWHUXMYNYdRcxg1h1FzGDWnRs2pUXNq1JwaNefpN+S3V0/6mvCPTxmf1vh0Gp8Gl2keny7j03V8uo1P9+Ep'
 '4zYxbhPjNjFuE+M2MW4T4zYxbhPjNjFuU43bVOM21bhNNW7Tk2/hXzzte+c/umR4WcPLaXg5foXm4eUyvFyHl9vwch9dMuwQww4x'
 '7BDDDjHsEMMOMewQww4x7BDDDtWwQzXsUA07VMMOPflO/eXrh/vRe/X5lmBbwXYKtsm1moPtEmzXYLsF2318S+AVgVcEXhF4ReAV'
 'gVcEXhF4ReAVgVcVeFWBVxV4VYFXT763f3Vzd3u8+2Hw7n65JlpXtJ6idXbV5mi9ROs1Wm/Rek/WRK4RuUbkGpFrRK4RuUbkGpFr'
 'RK4RuVaRaxW5VpFrFbn29NPgdLwb/ZqX8y3BtoLtFGyTazUH2yXYrsF2C7b7+JbAKwKvCLwi8IrAKwKvCLwi8IrAKwKvKvCqAq8q'
 '8KoCr558b//16Wr01n42ZXxa49NpfBpcpnl8uoxP1/HpNj7dh6eM28S4TYzbxLhNjNvEuE2M28S4TYzbxLhNNW5TjdtU4zbVuE1P'
 'voV/ffP67avhfza9XBOtK1pP0Tq7anO0XqL1Gq23aL0nayLXiFwjco3INSLXiFwjco3INSLXiFyryLWKXKvItYpce/ppcB/8zf3F'
 'mGRcyXhKxtEFm5PxkozXZLwl4z0YkxhGYhiJYSSGkRhGYhiJYSSGkRhGYlglhlViWCWGVWLYk2/635yCm/7FmGRcyXhKxtEFm5Px'
 'kozXZLwl4z0YkxhGYhiJYSSGkRhGYhiJYSSGkRhGYlglhlViWCWGVWLYk2/6vzm+Gv4CzPMtwbaC7RRsk2s1B9sl2K7Bdgu2+/iW'
 'wCsCrwi8IvCKwCsCrwi8IvCKwCsCryrwqgKvKvCqAq+efG//7fHu+MPYrf1syvi0xqfT+DS4TPP4dBmfruPTbXy6D08Zt4lxmxi3'
 'iXGbGLeJcZsYt4lxmxi3iXGbatymGrepxm2qcZuefAv/3c2Tfm3SR5cML2t4OQ0vx6/QPLxchpfr8HIbXu6jS4YdYtghhh1i2CGG'
 'HWLYIYYdYtghhh1i2KEadqiGHaphh2rYoaffqR9fvL56+afH0/XY7fpyTjavbD5l8/DSzdl8yeZrNt+y+R7Nyawjs47MOjLryKwj'
 's47MOjLryKwjs64y6yqzrjLrKrPuycfEt8fbh7EH+p+XDC9reDkNL8ev0Dy8XIaX6/ByG17uo0uGHWLYIYYdYtghhh1i2CGGHWLY'
 'IYYdYtihGnaohh2qYYdq2KEn36m/u7l6+Xzs50CeTRmf1vh0Gp8Gl2keny7j03V8uo1P9+Ep4zYxbhPjNjFuE+M2MW4T4zYxbhPj'
 'NjFuU43bVOM21bhNNW7T02/h96c3V6O/PO9iTDKuZDwl4+iCzcl4ScZrMt6S8R6MSQwjMYzEMBLDSAwjMYzEMBLDSAwjMawSwyox'
 'rBLDKjHsyTf97+9vX78Yu+WfTRmf1vh0Gp8Gl2keny7j03V8uo1P9+Ep4zYxbhPjNjFuE+M2MW4T4zYxbhPjNjFuU43bVOM21bhN'
 'NW7TwC389PB4fby9Gb2NX8zJ5pXNp2weXro5my/ZfM3mWzbfozmZdWTWkVlHZh2ZdWTWkVlHZh2ZdWTWVWZdZdZVZl1l1j35mPj9'
 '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'
 'VwReEXhF4BWBVwReEXhF4FUFXlXgVQVeVeDVk+/tvz3eHX8Yu7WfTRmf1vh0Gp8Gl2keny7j03V8uo1P9+Ep4zYxbhPjNjFuE+M2'
 'MW4T4zYxbhPjNjFuU43bVOM21bhNNW7Tk2/hv7t58i9q+jdLhpc1vJyGl+NXaB5eLsPLdXi5DS/30SXDDjHsEMMOMewQww4x7BDD'
 'DjHsEMMOMexQDTtUww7VsEM17NDT79SPL15fvfzT4+l67HZ9OSebVzafsnl46eZsvmTzNZtv2XyP5mTWkVlHZh2ZdWTWkVlHZh2Z'
 'dWTWkVlXmXWVWVeZdZVZ9+Rj4tvj7cPYA/3PS4aXNbychpfjV2geXi7Dy3V4uQ0v99Elww4x7BDDDjHsEMMOMewQww4x7BDDDjHs'
 'UA07VMMO1bBDNezQk+/U391cvXw+9nMgz6aMT2t8Oo1Pg8s0j0+X8ek6Pt3Gp/vwlHGbGLeJcZsYt4lxmxi3iXGbGLeJcZsYt6nG'
 'bapxm2rcphq36em38PvTm6vRX553MSYZVzKeknF0weZkvCTjNRlvyXgPxiSGkRhGYhiJYSSGkRhGYhiJYSSGkRhWiWGVGFaJYZUY'
 '9uSb/vf3t69fjN3yz6aMT2t8Oo1Pg8s0j0+X8ek6Pt3Gp/vwlHGbGLeJcZsYt4lxmxi3iXGbGLeJcZsYt6nGbapxm2rcphq3aeAW'
 'fnp4vD7e3ozexi/mZPPK5lM2Dy/dnM2XbL5m8y2b79GczDoy68isI7OOzDoy68isI7OOzDoy6yqzrjLrKrOuMuuefEz8/vHl4+j3'
 'Lp1vCbYVbKdgm1yrOdguwXYNtluw3ce3BF4ReEXgFYFXBF4ReEXgFYFXBF4ReFWBVxV4VYFXFXj15Hv7s7dvjn9+/uF3bD/59v6L'
 'Odm8svmUzcNLN2fzJZuv2XzL5ns0J7OOzDoy68isI7OOzDoy68isI7OOzLrKrKvMusqsq8y6kWNi+EcPn28JthVsp2CbXKs52C7B'
 'dg22W7Ddx7cEXhF4ReAVgVcEXhF4ReAVgVcEXhF4VYFXFXhVgVcVePX0e/v7d/dvjsN394s10bqi9RSts6s2R+slWq/ReovWe7Im'
 'co3INSLXiFwjco3INSLXiFwjco3ItYpcq8i1ilyryLWx0+Bq9K/7L9dE64rWU7TOrtocrZdovUbrLVrvyZrINSLXiFwjco3INSLX'
 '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'
 'Zzue7Xi249mOZzue7eXZXp7t6eH12dXttXNrPyMdNNKskRaNtGqkTSPtFim9p5+R0Eia42iOozmO5jia42iOozmO5nhpjqc38s8e'
 '37+7Pkp/eLiEqa+sTNhkwg4mbDZhiwlbTdhmwnYRhlkAZgGYBWAWgFkAZgGYBWAWgFkAZgFlFqCeTmUWkP6D0Oc/3p/Cn4z4j2CY'
 'sDJh6jU7mLDZhC0mbDVhmwnbRRhmAZgFYBaAWQBmAZgFYBaAWQBmAZgFlFlAmQWk5+bnP706KafcBw4Sx3pfk8Q5SJxZ4iwSZ5U4'
 'm8TZHQ6Sz0g+I/mM5DOSz0g+I/mM5DOSz0g+l+RzST7H587bq+j7oz5KQiN5727SSAeNNGukRSOtGmnTSLtFQnMczXE0x9EcR3Mc'
 'zXE0x9EcR3MczfHSHC/N8fSU+iL7uU4fA2GBtLc2WaCDBZot0GKBVgu0WaBdAmGZjWU2ltlYZmOZjWU2ltlYZmOZjWV2WWan59GX'
 'rx/upXPkHCW+qvJQk4c6eKjZQy0eavVQm4faNRSe7Xi249mOZzue7Xi249mOZzue7Xi2l2e7eOKUZ3v6ZRVf3dzdHu9+cE7CS9jB'
 'hM0mbDFhqwnbTNguwjDVSA+OS1iZMDMnzAIwC8AsALMAzAIwCyizgPQw+ep0vJO+Fu4cJb6q8lCThzp4qNlDLR5q9VCbh9o1FJ7t'
 'eLbj2Y5nO57teLbj2Y5nO57teLaXZ3t64vz6dCUdOGck7zWVRpo00kEjzRpp0UirRto00m6R0BxHcxzNcTTH0RxHcxzNcTTH0RxH'
 'c7w0x72zJf2bsa9vXr99ZX2BwCUME6a+zcmEHUzYbMIWE7aasM2E7SIMswDMAjALwCwAswDMAjALwCwAswDMAsosoMwC4qPu3vuH'
 'mwsWIst8j5PIOoisWWQtImsVWZvI2j0WoveI3iN6j+g9oveI3iN6j+g9oveI3pfofYnep2faNyfvTLtgIbLM9ziJrIPImkXWIrJW'
 'kbWJrN1jIXqP6D2i94jeI3qP6D2i94jeI3qP6H2J3pfovXmmpV+t95vjK+ur1s9R5aEOHmrxUJuGwrvseJcd77LjXXa8y17eZU97'
 '/u3x7viDkuAZCY3kvbtJIx000qyRFo20aqRNI+0WCc1xNMfRHEdzHM1xNMfRHEdzHM1xNMdLc7w0x71TKn3m/N1N9ItHPwbCApUF'
 '0q7RwQLNFmixQKsF2izQLoGwzMYyG8tsLLOxzMYyG8tsLLOxzMYyuyyzyzI7Pdh+9/ji9dXLPz2erpUz6ZKGSnPf6aTSDiptVmmL'
 'SltV2qbSdpOG2gJqC6gtoLaA2gJqC6gtoLaA2gJqC6W2UGoL7gmY/vHu2+Ptg/Knsp9BZYG0t3awQLMFWizQaoE2C7RLoPQ8+xlk'
 'mY1lNpbZWGZjmY1lNpbZWGZjmV2W2WWZXZbZ6XH03c3Vy+fKz6A+I6GRSiN51+mgkWaNtGikVSNtGmm3SGiOozmO5jia42iOozmO'
 '5jia42iOozlemuOlOZ4ed9/dn95cXTtfPXXBmkTWQWTNImsRWavI2kTW7rHiM+KchcgSvUf0HtF7RO8RvUf0HtF7RO9L9L5E782z'
 'I/3T0vf3t69fKF+ccUZCI5VG8q7TQSPNGmnRSKtG2jTSbpHQHEdzHM1xNMfRHEdzHM1xNMfRHEdzvDTHS3O8YsdPD4/Xx9sb6VS4'
 'oE0q7aDSZpW2qLRVpW0qbTdp+alxQUOlqS2gtoDaAmoLqC2gtoDaAmoLpbZQagvuKZP+yer3jy8fpe+0PEfhocpDidfq4KFmD7V4'
 'qNVDbR5q11B4tuPZjmc7nu14tuPZjmc7nu14tuPZXp7t5dmeHoXP3r45/vn58eScX7+godLcdzqptINKm1XaotJWlbaptN2kobaA'
 '2gJqC6gtoLaA2gJqC6gtoLaA2kKpLZTagnACWr+u4hyFhxLf4OShDh5q9lCLh1o91Oahdg2FZzue7Xi249mOZzue7Xi249mOZzue'
 '7eXZHp9f79/dvzlaZ84FTH1lZcImE3YwYbMJW0zYasI2E7aLMMwCMAvALACzAMwCMAvALACzAMwCMAsoswD1dCqjgCvpX8cuYZgw'
 '9W1OJuxgwmYTtpiw1YRtJmwXYZgFYBaAWQBmAZgFYBaAWQBmAZgFYBZQZgFlFpAedX949qlxyH3A4GCkNzU5mIODmR3M4mBWB7M5'
 'mF3B4FiMYzGOxTgW41iMYzGOxTgW41iMY3E5FpdjcXzAvDgdb+6UP0mdo/BQ4hucPNTBQ80eavFQq4faPNSuofBsx7Mdz3Y82/Fs'
 'T78u+o83V7cvjp98dvrpwfo12x9D4iPLRzZcy4OPnH3k4iNXH7n5yF1H4teDXw9+Pfj14NeDXw9+Pfj14NeDX0/59ZRfT/n1xOf4'
 '3/56fVJ+zt4ZCY1UGsm7TgeNNGukRSOtGmnTSLtFQnMczXE0x9EcR3MczXE0x9EcR3MczfHSHC/N8fjge//u/vmPzjF1hsJDiW9w'
 '8lAHDzV7qMVDrR5q81C7hsKzHc92PNvxbMezHc92PNvxbMezHc/28mwvz/b08Hr/l3vpNyeekdBI3rubNNJBI80aadFIq0baNNJu'
 'kdAcR3MczXE0x9EcR3MczXE0x9EcR3O8NMdLc3zslPr+6//07Ff/+dnf/49PH18/nP7PT177FxOGCVPf5mTCDiZsNmGLCVtN2GbC'
 'dhGGWQBmAZgFYBaAWQBmAZgFYBaAWQBmAWUWUGYBylEnHnTiMScecuIRJx5w4vEmHm7i0SYebOKxJh5q4pEmHmjicSYeZuJRJh5k'
 '4jEmHmLiESYeYOLxpR9eFdr+2dXttXMMnpHQSKWRvOt00EizRlo00qqRNo20WyQ0x9EcR3MczXE0x9EcR3MczXE0x9EcL83x0hxP'
 'D7zPHt+/uz5Kf167hGHC1Lc5mbCDCZtN2GLCVhO2mbBdhGEWgFkAZgGYBWAWgFkAZgGYBWAWgFlAmQWUWUB61H3+4/0p/NmB/wiG'
 'CVPf5mTCDiZsNmGLCVtN2GbCdhGGWQBmAZgFYBaAWQBmAZgFYBaAWQBmAWUWUGYB8VH306uTcsp94CBxrPc1SZyDxJklziJxVomz'
 'SZzd4SD5jOQzks9IPiP5jOQzks9IPiP5jORzST6X5HN87ry9ir6R7KMkNJL37iaNdNBIs0ZaNNKqkTaNtFskNMfRHEdzHM1xNMfR'
 'HEdzHM1xNMfRHC/N8dIcT0+pL7KfqfUxEBZIe2uTBTpYoNkCLRZotUCbBdolEJbZWGZjmY1lNpbZWGZjmY1lNpbZWGaXZXZ6Hn35'
 '+uFeOkfOUeKrKg81eaiDh5o91OKhVg+1eahdQ+HZjmc7nu14tuPZjmc7nu14tuPZjmd7ebaLJ076R6Cvbu5uj3c/OMfXJQwTpr7N'
 'yYQdTNhswhYTtpqwzYTtIgyzAMwCMAvALACzAMwCMAvALACzAMwCyiwgPei+Oh3vpK/TO0eJr6o81OShDh5q9lCLh1o91Oahdg2F'
 'Zzue7Xi249mOZzue7Xi249mOZzue7eXZLp446R+tfn26ks6uMxIayXt3k0Y6aKRZIy0aadVIm0baLRKa42iOozmO5jia42iOozmO'
 '5jia42iOl+Z4aY6np9TXN6/fvrK+DuIShglT3+Zkwg4mbDZhiwlbTdhmwnYRhlkAZgGYBWAWgFkAZgGYBWAWgFkAZgFlFlBmAfFR'
 'd+/9U9cFC5FlvsdJZB1E1iyyFpG1iqxNZO0eC9F7RO8RvUf0HtF7RO8RvUf0HtF7RO9L9L5E79Mz7ZuTd6ZdsBBZ5nucRNZBZM0i'
 'axFZq8jaRNbusRC9R/Qe0XtE7xG9R/Qe0XtE7xG9R/S+RO9L9N4809Ifvvub4yvri/PPUeWhDh5q8VCbhsK77HiXHe+y4112vMte'
 '3mVPe/7t8e74g/JUeUbyXtNBIy0aabNIaX1nJO2Kp88yZyTtc5c+x5yRNAvSZ5gzkufTbpFKM7O0u4p3p0ufW353E/0y04+BsEBl'
 'gbRrdLBAswVaLNBqgTYLtEsgLLOxzMYyG8tsLLOxzMYyG8tsLLOxzC7L7LLMTg+23z2+eH318k+Pp2vlTLqkodLcdzqptINKm1Xa'
 'otJWlbaptN2kobaA2gJqC6gtoLaA2gJqC+lB9+3x9kH5o8DPICxQWaDJAh0s0GyBFgukebRZoF0CYZmNZTaW2VhmY5mNZTaW2dod'
 'EstsLLPLMrsss9M/Cnx3c/XyufKjfc9IaCTv3U0a6aCRZo20aKRVI20aabdIaI6jOY7mOJrjaI6jOY7mOJrjaI6jOV6a46U5Hp9S'
 '96c3V9KvXb5gIbLM9ziJrIPImkXWIrJWkbWJrN1jIXqP6D2i94jeI3qP6D2i94jeI3qP6H2J3pfovXmmpV9f8P397esXyul4RkIj'
 'lUbyrtNBI80aadFIq0baNNJukdAcR3MczXE0x9EcR3MczXE0x9EcR3O8NMdLc7w0x/Pz7vTweH28vZHOvAsaKq1UmnvdDiptVmmL'
 'SltV2qbSdpOG2gJqC6gtoLaA2gJqC6gtoLaA2gJqC6W2UGoL6Vn6+8eXj9J3wp2j8FDiG5w81MFDzR5q8VCrh9o81K6h8GzHsx3P'
 'djzb8WzHsx3Pdjzb8WzHs70828uzPT28nr19c/zz8+PJOb9+QUOlue90UmkHlTartEWlrSptU2m7SUNtAbUF1BZQW0BtAbUF1BZQ'
 'W0BtAbWFUlsotQXhBLR+ncA5Cg8lvsHJQx081OyhFg+1eqjNQ+0aCs92PNvxbMezHc92PNvxbMezHc92PNvLsz0+v96/u39ztM6c'
 'C5j6ysqETSbsYMJmE7aYsNWEbSZsF2GYBWAWgFkAZgGYBWAWgFkAZgGYBWAWUGYB6ulURgFX0r+OXcIwYerbnEzYwYTNJmwxYasJ'
 '20zYLsIwC8AsALMAzAIwC8AsALMAzAIwC8AsoMwCyiwgPer+8OxT45D7gDkomFSED5hdwZRzbdJP+wdM+gl/cTre3ClPNucoPJT4'
 'BicPdfBQs4daPNTqoTYPtWsoPNvxbMezHc92PNvTr9T/483V7YvjJ5+dfnqwfi3px5D4yPKRDdfy4CNnH7n4yNVHbj5y15H49eDX'
 'g18Pfj349eDXg18Pfj349eDXU3495ddTfj3xOf63v16flJ8TdkZCI5VG8q7TQSPNGmnRSKtG2jTSbpHQHEdzHM1xNMfRHEdzHM1x'
 'NMfRHEdzvDTHS3M8Pvjev7t//qNzTJ2h8FDiG5w81MFDzR5q8VCrh9o81K6h8GzHsx3Pdjzb8WzHsx3Pdjzb8WzHs70828uzPT28'
 '3v/lXvotYWckNJL37iaNdNBIs0ZaNNKqkTaNtFskNMfRHEdzHM1xNMfRHEdzHM1xNMfRHC/N8dIcf/op9exfP/3VF998+tn/In36'
 '+PrhdP6Tt/5DAvif7UaAOgwCwo8//tE/u7q9Hv/gP6+HPvbj+3fXx+C9XwBGXsHnP96fLr5uPgIMvYKfXp2GP/j/3g593LdXZ381'
 'Mb4eet3/Zz3yyr84/4fC4fHIR/7y9cN98LHP5iMf/aubu9vj3Q/jH/8CMPQKTse7oJWz+chH//XpKvjgP69HPvbXN6/fvkq8uwAM'
 'vYL77JN/vh/5+N+cso9/vh/5+L85vkraO5uPfPSz31FOsh752Be/inh4PPSR/82vj8wII6/h4revDY9HPvLlb9cZXw997F/8doRk'
 'P/LxL38m9fh67GP/8md+ZoSR1/CLH8sWzEc++r/9sTkZYfA1JMft+beKj3z0X34/awQYfgVXgQOX31gx8Ao+fN8Bw9Ohj3r5hcnB'
 'fOSj/4MvBxQwQ6/m4usmxtdDH/vyn8CC+chHv/zrzPH1v/9jf/vt7//1Y3+f87/+cuiT//n3Q+//+09vfnr+4yePp/sf3l69/6/j'
 'XJq41cSdmriHJu7cxF2auGsTd2vi7j1cmnqjqTeaeqOpN5p6o6k3mnqjqTeaeqOpt2rqrZp6q6beSu6t5+mh59mh58mh57mh56mh'
 '55mh54mh53mh52mh51mh50mh5zmh5ymh5xmh5wmh5/mg5+mg59mg58mg57mg56mg55mg54lAfx74+QsUxMeBMygd0OqAtlzTQwd0'
 '7oAuHdC1A7p1QPcGKB1F0VEUHUXRURQdRdFRFB1F0VEUHUXRUVR1FFUdRVVHUea5f/6VgebRf8GliVtN3K7re2jizk3cpYm7NnG3'
 'Ju7ew6WpN5p6o6k3mnqjqTeaeqOpN5p6o6k3mnqrpt6qqbdq6k18frj4un7x+eGSSxO3mrhd1/fQxJ2buEsTd23ibk3cvYdLU280'
 '9UZTbzT1RlNvNPVGU2809UZTbzT1Vk29VVNv1dSb+fzwv781z3x0+IDER5aPbLiWBx85+8jFR64+cvORu47Erwe/Hvx68OvBrwe/'
 'Hvx68OvBrwe/nvLrKb+e8usxz/GLb5P3oXRAqwPack0PHdC5A7p0QNcO6NYB3RugdBRFR1F0FEVHUXQURUdRdBRFR1F0FEVHUdVR'
 'VHUUVR1Fief+F//218OITBqY1cDsuJ6HBubcwFwamGsDc2tg7j6Tho5o6IiGjmjoiIaOaOiIho5o6IiGjmjoqBo6qoaOqqEj8Xw/'
 '+1ls4gl/TqWFWi3Unut6aKHOLdSlhbq2ULcW6t5BpaUtWtqipS1a2qKlLVraoqUtWtqipS1a2qqWtqqlrWppS3weuPjZqOITwSWX'
 'Jm41cbuu76GJOzdxlybu2sTdmrh7D5em3mjqjabeaOqNpt5o6o2m3mjqjabeaOqtmnqrpt6qqTfz+eHnn21uPj2cUWmhVgu157oe'
 'WqhzC3Vpoa4t1K2FundQaWmLlrZoaYuWtmhpi5a2aGmLlrZoaYuWtqqlrWppq1raEp8Hfv51I+LjwBmUDmh1QFuu6aEDOndAlw7o'
 '2gHdOqB7A5SOougoio6i6CiKjqLoKIqOougoio6i6CiqOoqqjqKqoyjx3L/4PV/i0X/JpYlbTdyu63to4s5N3KWJuzZxtybu3sOl'
 'qTeaeqOpN5p6o6k3mnqjqTeaeqOpN5p6q6beqqm3aurNfH64b/kyhAssPdjqwTZd20MPdu7BLj3YtQe79WD3Fiw9ldFTGT2V0VMZ'
 'PZXRUxk9ldFTGT2V0VNZ9VRWPZVVT2Xic8L5r9MWnxMusPRgqwfbdG0PPdi5B7v0YNce7NaD3Vuw9FRGT2X0VEZPZfRURk9l9FRG'
 'T2X0VEZPZdVTWfVUVj2Vic8Jvzm+avg+x3MqLdRqofZc10MLdW6hLi3UtYW6tVD3DiotbdHSFi1t0dIWLW3R0hYtbdHSFi1t0dJW'
 'tbRVLW1VS1vi88Bvj3fHH+zHgTMoHdDqgLZc00MHdO6ALh3QtQO6dUD3BigdRdFRFB1F0VEUHUXRURQdRdFRFB1F0VFUdRRVHUVV'
 'R1Hiuf+7m4c39rH/M5MGZjUwO67noYE5NzCXBubawNwamLvPpKEjGjqioSMaOqKhIxo6oqEjGjqioSMaOqqGjqqho2royDzfH1+8'
 'vnr5p8fTtX3IX4LpAlcXuO0aH7rAcxd46QKvXeCtC7w3gekqj67y6CqPrvLoKo+u8ugqj67y6CqPrvKqq7zqKq+6yhOfK7493j7Y'
 'f2/wM5MGZjUwO67noYE5NzCXBubawNwamLvPpKEjGjqioSMaOqKhIxo6oqEjGjqioSMaOqqGjqqho2roSDzfv7u5evnc/v2GZ1A6'
 'oNUBbbmmhw7o3AFdOqBrB3TrgO4NUDqKoqMoOoqioyg6iqKjKDqKoqMoOoqio6jqKKo6iqqOosxz//705upa/8aACyw92OrBNl3b'
 'Qw927sEuPdi1B7v1YPcWLD2V0VMZPZXRUxk9ldFTGT2V0VMZPZXRU1n1VFY9lVVPZeJzwvf3t69f2E8JZ1A6oNUBbbmmhw7o3AFd'
 'OqBrB3TrgO4NUDqKoqMoOoqioyg6iqKjKDqKoqMoOoqio6jqKKo6iqqOotRz//TweH28vfHP/gswXeDqArdd40MXeO4CL13gtQu8'
 'dYH3JjBd5dFVHl3l0VUeXeXRVR5d5dFVHl3l0VVedZVXXeVVV3nic8XvH18++j+P6JxKC7VaqD3X9dBCnVuoSwt1baFuLdS9g0pL'
 'W7S0RUtbtLRFS1u0tEVLW7S0RUtbtLRVLW1VS1vV0pb4PPDs7Zvjn58fT/ojwS/AdIGrC9x2jQ9d4LkLvHSB1y7w1gXem8B0lUdX'
 'eXSVR1d5dJVHV3l0lUdXeXSVR1d51VVedZVXXeW5zxUNv4D5nEoLtVqoPdf10EKdW6hLC3VtoW4t1L2DSktbtLRFS1u0tEVLW7S0'
 'RUtbtLRFS1u0tFUtbVVLW9XSlvk88P7d/ZtjwxPBBZcmbjVxu67voYk7N3GXJu7axN2auHsPl6beaOqNpt5o6o2m3mjqjabeaOqN'
 'pt5o6q2aequm3qqpN/v54cr/yoVLLk3cauJ2Xd9DE3du4i5N3LWJuzVx9x4uTb3R1BtNvdHUG0290dQbTb3R1BtNvdHUWzX1Vk29'
 'VVNv4vPDH559Kj85fCCiE0sn+tfxoBNnnbjoxFUnbjpxt4nozaA3g94MejPozaA3g94MejPozaA3U3ozpTdTejPmef3idLy5s/+0'
 'f06lhVot1J7remihzi3UpYW6tlC3FureQaWlLVraoqUtWtqipS1a2qKlLVraoqUtWtqqlraqpa1qaUt8HvjjzdXti+Mnn51+ejj6'
 '/wrwMTqt9Gql9173Qyt9bqUvrfS1lb610vdOOq2t0toqra3S2iqtrdLaKq2t0toqra3S2mq1tlqtrVZrq+bzzN/+en2yf+/DGZQO'
 'aHVAW67poQM6d0CXDujaAd06oHsDlI6i6CiKjqLoKIqOougoio6i6CiKjqLoKKo6iqqOoqqjKPPcf//u/vmP+sF/RqWFWi3Unut6'
 'aKHOLdSlhbq2ULcW6t5BpaUtWtqipS1a2qKlLVraoqUtWtqipS1a2qqWtqqlrWppS3weeP+X+4c39j9nnEHpgFYHtOWaHjqgcwd0'
 '6YCuHdCtA7o3QOkoio6i6CiKjqLoKIqOougoio6i6CiKjqKqo6jqKKo6ijLO/Wd/+ObzX30///3/+PTx9cPpH/yGh/vX/+O//Sni'
 'IfNK5k0y7yDzZpm3yLxV5m0yb3d5yH0g94HcB3IfyH0g94HcB3IfyH0g91FyHyX14Z5u7tnmnmzuueaeau6Z5p5o7nnmnmbuWeae'
 'ZO455p5i7hnmnmDu+eWeXu7Z5Z5c7rnlnlramfXZ1e21dmSdwdRXViZsMmEHEzabsMWErSZsM2G7CMMsALMAzAIwC8AsALMAzAIw'
 'C8AsALOAMgswTqfH9++uj96fqS559usrmTfJvIPMm2XeIvNWmbfJvN3lIfeB3AdyH8h9IPeB3AdyH8h9IPeB3EfJfQjn2+c/3p/+'
 '0Q8Jz3n26yuZN8m8g8ybZd4i81aZt8m83eUh94HcB3IfyH0g94HcB3IfyH0g94HcR8l9GOfbT69O1tH2ASW+qvJQk4c6eKjZQy0e'
 'avVQm4faNRSe7Xi249mOZzue7Xi249mOZzue7Xi2l2e7ceK8vfr4dxuGMPWVlQmbTNjBhM0mbDFhqwnbTNguwjALwCwAswDMAjAL'
 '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'
 'AjALwCwAswDMAjALwCwAs4AyCyizgDILKLOAdAn/7otPjfX7HQYHUw5mcjDSJZ4dzOJgVgezOZhdweBYjGMxjsU4FuNYjGMxjsU4'
 'FuNYjGNxORaXY3E5FpdjcbzuXl/Ot2+V7zivUXio8lCThxIv++yhFg+1eqjNQ+0aCs92PNvxbMezHc92PNvxbMezHc92PNvLs708'
 '28uzvTzb05X6+9ubu9fnTz67fPNwln6Y+/eQ+MjykZOPbLg9s49cfOTqIzcfuetI/Hrw68GvB78e/Hrw68GvB78e/Hrw6ym/nvLr'
 'Kb+e8uuJHw3+8udXF+UPJV+R0EilkSaN5F3xWSMtGmnVSJtG2i0SmuNojqM5juY4muNojqM5juY4muNojpfmeGmOl+Z4aY7Hm/Pj'
 't/cvv3JW5xUKD1UeavJQ4mWfPdTioVYPtXmoXUPh2Y5nO57teLbj2Y5nO57teLbj2Y5ne3m2l2d7ebaXZ3u6Uj/+6V76WPYrEhqp'
 'NNKkkbwrPmukRSOtGmnTSLtFQnMczXE0x9EcR3MczXE0x9EcR3MczfHSHC/N8dIcL83xoc35H1/86Ac//NmP/+MPfvqjH/zLF3/9'
 'b58+vnu4XP9R5P/wyYtffpZykDglcSaJc5I4s8RZJM4qcTaJszscJJ+RfEbyGclnJJ+RfEbyGclnJJ+RfC7J55J8LsnnCn12tpez'
 'u5zN5ewtZ2s5O8vZWM6+craVs6ucTeXsKWdLOTvK2VDOfnK2k7ObnM3k7CVnKzk7ydlI5j6qcXc/u7l7FS+1KwgGpAzIZECUCzsb'
 'kMWArAZkMyC7AMEwFsNYDGMxjMUwFsNYDGMxjMUwFsPYMowtw9gyjA2212ePH799dc6/n3rKQeKUxLGuz0nizBJnkTirxNkkzu5w'
 'kHxG8hnJZySfkXxG8hnJZySfkXxG8rkkn0vyuSSfg/31w6/uL0/+AqzCQeKUxLGuz0nizBJnkTirxNkkzu5wkHxG8hnJZySfkXxG'
 '8hnJZySfkXxG8rkkn0vyuSSfk/31zdeXdHV9hyBHVI4QrsUpR8w5YskRa47YcsQeI8jtJLeT3E5yO8ntJLeT3E5yO8ntJLezcjsr'
 't7NyO5M98uHm6t+Z5RAMSBkQ5ZqcDMhsQBYDshqQzYDsAgTDWAxjMYzFMBbDWAxjMYzFMBbDWAxjyzC2DGPLMFbZO8GbH350/QfH'
 'YgYCowTGJDCMazoLjEVgrAJjExh7zkDwFMFTBE8RPEXwFMFTBE8RPEXwFMHTEjwtwdMSPC3B02BH/fjdw32+pa4pKJRSKJNCca7u'
 'rFAWhbIqlE2h7AYFxV0Ud1HcRXEXxV0Ud1HcRXEXxV0Ud0txtxR3S3G3FHeDrfaT27d357dfxnvtKQeJUxJnkjjWdZ4lziJxVomz'
 'SZzd4SD5jOQzks9IPiP5jOQzks9IPiP5jORzST6X5HNJPgdb8CeX89v8zX/XFBRKKRTnupwUyqxQFoWyKpRNoewGBcVdFHdR3EVx'
 'F8VdFHdR3EVxF8VdFHdLcbcUd0tx19lHwXdlP73c5EvtCoIBKQMyGRDlws4GZDEgqwHZDMguQDCMxTAWw1gMYzGMxTAWw1gMYzGM'
 'xTC2DGPLMLYMY4Pt9bPbdx++Ft6L8ZSDxCmJY12fk8SZJc4icVaJs0mc3eEg+YzkM5LPSD4j+YzkM5LPSD4j+Yzkc0k+l+RzST4n'
 '++te+WXWEwwOphyMdG1ODmZ2MIuDWR3M5mB2BYNjMY7FOBbjWIxjMY7FOBbjWIxjMY7F5VhcjsXlWCztqeDHhD+/KOvuCQYHUw5m'
 'cjDSJZ4dzOJgVgezOZhdweBYjGMxjsU4FuNYjGMxjsU4FuNYjGNxORaXY3E5FpdjcbDufnH+WngH/jUFhVIKZVIoztWdFcqiUFaF'
 'simU3aCguIviLoq7KO6iuIviLoq7KO6iuIvibinuluJuKe4Ga+2X57fnL9N1dAXBgJQBUa7JyYDMBmQxIKsB2QzILkAwjMUwFsNY'
 'DGMxjMUwFsNYDGMxjMUwtgxjyzC2DGOVvRN8M/Wr26sPUY4ZCIwSGJPAMK7pLDAWgbEKjE1g7DkDwVMETxE8RfAUwVMETxE8RfAU'
 'wVMET0vwtARPS/C0BE+THfX4+t3Nmz88Xl6li+opCAtUFmiyQNrFni3QYoFWC7RZoF0CYZmNZTaW2VhmY5mNZTaW2VhmY5mNZXZZ'
 'Zpdldllml2V2sCB/fb57SL+J+56BwCiBMQkM45rOAmMRGKvA2ATGnjMQPEXwFMFTBE8RPEXwFMFTBE8RPEXwtARPS/C0BE+DRfWb'
 '25s3L9M/Kn8FwYCUAVGuycmAzAZkMSCrAdkMyC5AMIzFMBbDWAxjMYzFMBbDWAxjMYzFMLYMY8swtgxjlb0TfHP0m/vL+5tX8fsF'
 'n2BwMOVgJgcjXeLZwSwOZnUwm4PZFQyOxTgW41iMYzGOxTgW41iMYzGOxTgWl2NxORaXY3Gw7F7c3717nW6pKwgGpAyIck1OBmQ2'
 'IIsBWQ3IZkB2AYJhLIaxGMZiGIthLIaxGMZiGIthLIaxZRhbhrFlGKvsnUqMvTw8vjrf3eYL7AkIC1QWaLJA2sWeLdBigVYLtFmg'
 'XQJhmY1lNpbZWGZjmY1lNpbZWGZjmY1ldllml2V2WWaXZXawIH/7+OYx/0fL1xQUSimUSaE4V3dWKItCWRXKplB2g4LiLoq7KO6i'
 'uIviLoq7KO6iuIviLoq7pbhbiruluBssti8+vD//8eX5Eq+kvwFhgcoCadfoZIFmC7RYoNUCbRZol0BYZmOZjWU2ltlYZmOZjWU2'
 'ltlYZmOZXZbZZZldltnZXhM+M+WagkIpheJcl5NCmRXKolBWhbIplN2goLiL4i6KuyjuoriL4i6KuyjuoriL4m4p7pbibinuOvso'
 '+OnhFx+/vX9/FvbaEw4SpyTOJHGs6zxLnEXirBJnkzi7w0HyGclnJJ+RfEbyGclnJJ+RfEbyGcnnknwuyeeSfK7Q55v8919POUic'
 'kjjW9TlJnFniLBJnlTibxNkdDpLPSD4j+YzkM5LPSD4j+YzkM5LPSD6X5HNJPpfks7W/gu/jfvfFp+EG/I5ATKiYMMWE/ErOMWGJ'
 'CWtM2GLCnhKInSR2kthJYieJnSR2kthJYieJnSR2smInK3ayYieDvfO715fz7dv0u6ZrCgqlFIpzXU4KZVYoi0JZFcqmUHaDguIu'
 'irso7qK4i+Iuirso7qK4i+IuiruluBvsod/f3ty9Pn/y2eWbh3P+E7S/R3P/t5VKm1TaSaXNKm1RaatK21TabtJQW0BtAbUF1BZQ'
 'W0BtAbUF1BZQW0BtodQW3J1VagulthD8RO/3f/nzq0v6pxGvIBiQMiCTAVEu7GxAFgOyGpDNgOwCBMNYDGMxjMUwFsNYDGMxjMUw'
 'FsNYDGPLMLYMY8swNtliH7+9f/lVvHiuKCiUUijOdTkplFmhLAplVSibQtkNCoq7KO6iuIviLoq7KO6iuIviLoq7KO6W4m4p7pbi'
 'rrOPgu+mPv7pPv84yisIBqQMyGRAlAs7G5DFgKwGZDMguwDBMBbDWAxjMYzFMBbDWAxjMYzFMBbD2DKMLcPYMowd2F4vfviDH/7o'
 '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'
 'JfdRUh833u+Bn/KQeSXz7Ot3knmzzFtk3irzNpm3uzzkPpD7QO4DuQ/kPpD7QO4DuQ/kPpD7KLmPkvsouQ97/wrfT//ui0+lTf4d'
 'CY1UGmnSSN4VnzXSopFWjbRppN0ioTmO5jia42iOozmO5jia42iOozmO5nhpjpfmeGmOC/vzd68v59u31nev1zRUWqk097qdVNqs'
 '0haVtqq0TaXtJg21BdQWUFtAbQG1BdQWUFtAbQG1BdQWSm1B2KO/v725e33+5LPLNw9n7yevf4/a87+1WqhTC/XUQp1bqEsLdW2h'
 'bi3UvYNKS1u0tEVLW7S0RUtbtLRFS1u0tEVLW7S0VS1t9ezYammrWtoSfhL8+7/8+dXF+tPRVzBMWJmwyYSpN2A2YYsJW03YZsJ2'
 'EYZZAGYBmAVgFoBZAGYBmAVgFoBZAGYBZRZQZgFlFmBs44/f3r/8SlucVzRUWqk097qdVNqs0haVtqq0TaXtJg21BdQWUFtAbQG1'
 'BdQWUFtAbQG1BdQWSm2h1BZKbcHdp8J3tR//dP/dR5v/kwnDhJUJm0yYegNmE7aYsNWEbSZsF2GYBWAWgFkAZgGYBWAWgFkAZgGY'
 'BWAWUGYBZRZQZgFjW/jzz/+V9LMf/MsXf/1vnz6+e7hc/1Xn//A/ad+8/OqT9998eX54/T/+2/tP3p4/+fDl5f79bXwIRxxSRxwy'
 'HXHI6YhD5iMOWY44ZD3ikO2IQ/YDDuGI4jmieI4oniOK54jiOaJ4jiieI4rniOI5ovg6ovg6ovg6ovjqLP6Ap64DnrkOeOI64Hnr'
 'gKetA561DnjSOuA564CnrAOesQ54wjrg+eqAp6sDnq0OeLI64LnqgKeqA56pDniiOuB56oCnqQOepQ54kjrsOaqa6v7s5u5V75Pa'
 '1Qm0n1DtJ0ztJ/Tf6bn9hKX9hLX9hK39hL37BNqbpr1p2pumvWnam6a9adqbpr1p2pumvelqb7ram672prseyT57/Pjtq3PzD7ee'
 'HsIRh9QRhxxyT05HHDIfcchyxCHrEYdsRxyyH3AIRxTPEcVzRPEcUTxHFM8RxXNE8RxRPEcUzxHF1xHF1xHF1xHFdz13/fCr+8uT'
 'j0zoP4QjDqkjDjnknpyOOGQ+4pDliEPWIw7ZjjhkP+AQjiieI4rniOI5oniOKJ4jiueI4jmieI4oniOKryOKryOKryOKb3vu+ubr'
 'S+sj13d8mvnVzO++/qdm/tzMX5r5azN/a+bvvXya+6W5X5r7pblfmvuluV+a+6W5X5r7pbnfau63mvut5n7bnn8+3Fz9XZzmE2g/'
 'odpP6L8Pp/YT5vYTlvYT1vYTtvYT9u4TaG+a9qZpb5r2pmlvmvamaW+a9qZpb5r2pqu96Wpvutqb7n9e6nrH+o+uPz6g9wC6D6ju'
 'A6buA9pv8tx9wNJ9wNp9wNZ9wN58AN0l010y3SXTXTLdJdNdMt0l010y3SXTXXJ1l1zdJVd3ydVdcteD14/fPdw3P3pdH0H/EdV/'
 'xNR/xAG3e+4/Yuk/Yu0/Yus/Ym8/gv666a+b/rrpr5v+uumvm/666a+b/rrpr7v6667+uqu/7uqvu+tR7Se3b+/Ob7/sfVh7eghH'
 'HFJHHDIdccghN34+4pDliEPWIw7ZjjhkP+AQjiieI4rniOI5oniOKJ4jiueI4jmieI4oniOKryOKryOKryOK73q0+8nl/Lb53yhe'
 'H0H/EdV/xAH34tR/xNx/xNJ/xNp/xNZ/xN5+BP110183/XXTXzf9ddNfN/110183/XXTX3f11139dVd/3Qc8R3X9iOynl5vmJ7Wr'
 'E2g/odpPmNpP6L/Tc/sJS/sJa/sJW/sJe/cJtDdNe9O0N01707Q3TXvTtDdNe9O0N01709XedLU3Xe1Ndz2S/ez23Yevu996//QQ'
 'jjikjjjkkHtyOuKQ+YhDliMOWY84ZDvikP2AQziieI4oniOK54jiOaJ4jiieI4rniOI5oniOKL6OKL6OKL6OKL7tueu+/51cT87g'
 'gDPqgDOOuB+nA86YDzhjOeCM9YAztgPO2PvP4IDOOaBzDuicAzrngM45oHMO6JwDOueAzjmg8zqg8zqg8zqg8yOer7p+1/jzS/8z'
 '3JMzOOCMOuCM6YAzjrjn8wFnLAecsR5wxnbAGXv/GRzQOQd0zgGdc0DnHNA5B3TOAZ1zQOcc0DkHdF4HdF4HdF4HdF4HdN71DPeL'
 '89fdf/3i+gj6j6j+I6b+Iw643XP/EUv/EWv/EVv/EXv7EfTXTX/d9NdNf930101/3fTXTX/d9NdNf93VX3f11139dXc9q/3y/Pb8'
 'Zetj1NUJtJ9Q7Sf034dT+wlz+wlL+wlr+wlb+wl79wm0N01707Q3TXvTtDdNe9O0N01707Q3TXvT1d50tTdd7U33Py91/WTrV7cP'
 '71sfyL4/gO4DqvuAqfuA9ps8dx+wdB+wdh+wdR+wNx9Ad8l0l0x3yXSXTHfJdJdMd8l0l0x3yXSXXN0lV3fJ1V1ydZfc9uD1+Prd'
 'zZs/PF5etT59PT2FQ06pQ06ZDjnlmLs/H3LKcsgp6yGnbIecsh9xCoe0zyHtc0j7HNI+h7TPIe1zSPsc0j6HtM8h7dch7dch7dch'
 '7dch7Xc99f36fPfQ+uO27w+g+4DqPmDqPqD9Js/dByzdB6zdB2zdB+zNB9BdMt0l010y3SXTXTLdJdNdMt0l010y3SVXd8nVXXJ1'
 'l9z19PWb25s3L7/pfDC6OoH2E6r9hP77cGo/YW4/YWk/YW0/YWs/Ye8+gfamaW+a9qZpb5r2pmlvmvamaW+a9qZpb7ram672pqu9'
 '6f7npa6fVP3m/vL+5lXvv3l8cgYHnFEHnDEdcMYR93w+4IzlgDPWA87YDjhj7z+DAzrngM45oHMO6JwDOueAzjmgcw7onAM654DO'
 '64DO64DO64DOu57gXtzfvXvd+nR1dQLtJ1T7Cf334dR+wtx+wtJ+wtp+wtZ+wt59Au1N09407U3T3jTtTdPeNO1N09407U3T3nS1'
 'N13tTVd70/3PS9XW9OXh8dX57rb5qezJKRxySh1yynTIKcfc/fmQU5ZDTlkPOWU75JT9iFM4pH0OaZ9D2ueQ9jmkfQ5pn0Pa55D2'
 'OaR9Dmm/Dmm/Dmm/Dmm/Dmm/66nvt49vHpv/tOv1EfQfUf1HTP1HHHC75/4jlv4j1v4jtv4j9vYj6K+b/rrpr5v+uumvm/666a+b'
 '/rrpr5v+uqu/7uqvu/rr7npa++LD+/MfX54vvY9Sf3MKh5xSh5xyzH05HXLKfMgpyyGnrIecsh1yyn7EKRzSPoe0zyHtc0j7HNI+'
 'h7TPIe1zSPsc0j6HtF+HtF+HtF+HtN/4PHbz8o/dD2P/8wj6j6j+Iw64F6f+I+b+I5b+I9b+I7b+I/b2I+ivm/666a+b/rrpr5v+'
 'uumvm/666a+b/rqrv+7qr7v66z7gOarrV5BffPz2/v25+2HtySEccUgdcch0xCGH3Pj5iEOWIw5ZjzhkO+KQ/YBDOKJ4jiieI4rn'
 'iOI5oniOKJ4jiueI4jmieI4ovo4ovo4ovo4ovjqLv2l+89fTQzjikDrikEPuyemIQ+YjDlmOOGQ94pDtiEP2Aw7hiOI5oniOKJ4j'
 'iueI4jmieI4oniOK54jiOaL4OqL4OqL4OqL4Q567un6o9rsvPu18rPsOTy++evFTL7751s69+KUXv/bit1783oqnt1p6q6W3Wnqr'
 'pbdaeqult1p6q6W3Wnqrrd5qq7fa6q2262Hqd68v59u3rT/Cuj6C/iOq/4gD7sWp/4i5/4il/4i1/4it/4i9/Qj666a/bvrrpr9u'
 '+uumv27666a/bvrrpr/u6q+76/np97c3d6/Pn3x2+ebh3PzLtL931IFfVR131HTcUafjjpqPO2o57qj1uKO2447aDzuK414tOO7V'
 'guNeLTju1YLjXi047tWC414tOO7VguNeLTju1aKOe7U48Impjnu1qONeLbp+uff7v/z51aX14yKvTqD9hGo/YWo/of9Oz+0nLO0n'
 'rO0nbO0n7N0n0N407U3T3jTtTdPeNO1N09407U3T3jTtTVd709XedLU33fZo9vHb+5df9T4wXR1B/xHVf8QB9+LUf8Tcf8TSf8Ta'
 'f8TWf8TefgT9ddNfN/110183/XXTXzf9ddNfN/1101939ddd/XVXf90HPEd1/Wjr45/uH963/hL16gTaT6j2E6b2E/rv9Nx+wtJ+'
 'wtp+wtZ+wt59Au1N09407U3T3jTtTdPeNO1N09407U3T3nS1N13tTVd708oj2Ysf/Oj/+M0Pfv7r3/7zD37+m7/+h08f3z1crj+x'
 '8a8k/vr/+OTjf//m/b+e8Xi5//LDzcf/HHFp4lYTd2rinpq4cxN3aeKuTdytibv3cGnqjabeaOqNpt5o6o2m3mjqjabeaOqNpt6q'
 'qbdq6q2aequm3krureeppOeZpOeJpOd5pOdppOdZpOdJpOc5pOcppOcZpOcJpOf5o+fpo+fZo+fJo+e5o+epo+eZo+eJo+d5o+dp'
 'o+dZo+dJo+c5Q3/K+Ozm7pX+kHEFpQNaHdCpA9pyo+YO6NIBXTugWwd0b4DSURQdRdFRFB1F0VEUHUXRURQdRdFRFB1FVUdR1VFU'
 'dRRVHUWZDxOPH799dfZ/aPGUSxO3mrhTE7frvs1N3KWJuzZxtybu3sOlqTeaeqOpN5p6o6k3mnqjqTeaeqOpN5p6q6beqqm3auqt'
 'mnoTn0t++NX95cmHo7VwaeJWE3dq4nbdt7mJuzRx1ybu1sTde7g09UZTbzT1RlNvNPVGU2809UZTbzT1RlNv1dRbNfVWTb1VU2/m'
 'c8k3X1/sR5LvkPjI8pGTj2y4PbOPXHzk6iM3H7nrSPx68OvBrwe/Hvx68OvBrwe/Hvx68Ospv57y6ym/nvLrMR8NPtxc/bEVH0oH'
 'tDqgUwe05UbNHdClA7p2QLcO6N4ApaMoOoqioyg6iqKjKDqKoqMoOoqioyg6iqqOoqqjqOooqjqKEh8mfnT9mQo6kwZmNTCnBmbH'
 'PZobmEsDc21gbg3M3WfS0BENHdHQEQ0d0dARDR3R0BENHdHQEQ0dVUNH1dBRNXRUDR2Jzww/fvdw7z81XFNpoVYLdWqh9tytuYW6'
 'tFDXFurWQt07qLS0RUtbtLRFS1u0tEVLW7S0RUtbtLRFS1vV0la1tFUtbVVLW+JTxk9u396d336pP2c85dLErSbu1MTtum9zE3dp'
 '4q5N3K2Ju/dwaeqNpt5o6o2m3mjqjabeaOqNpt5o6o2m3qqpt2rqrZp6q6bezOeSy/mt/+9Frqm0UKuFOrVQe+7W3EJdWqhrC3Vr'
 'oe4dVFraoqUtWtqipS1a2qKlLVraoqUtWtqipa1qaata2qqWtqqlLfEp46eXG/8h4wpKB7Q6oFMHtOVGzR3QpQO6dkC3DujeAKWj'
 'KDqKoqMoOoqioyg6iqKjKDqKoqMoOoqqjqKqo6jqKKo6ihIfJn52++7D1w1v9HzKpYlbTdypidt13+Ym7tLEXZu4WxN37+HS1BtN'
 'vdHUG0290dQbTb3R1BtNvdHUG029VVNv1dRbNfVWTb2ZzyX3Le/weIKlB1s92KkH23TL5h7s0oNde7BbD3ZvwdJTGT2V0VMZPZXR'
 'Uxk9ldFTGT2V0VMZPZVVT2XVU1n1VFY9lYmPHz+/tDx+PMHSg60e7NSDbbplcw926cGuPditB7u3YOmpjJ7K6KmMnsroqYyeyuip'
 'jJ7K6KmMnsqqp7Lqqax6KqueysTHj1+cv274Z7TXVFqo1UKdWqg9d2tuoS4t1LWFurVQ9w4qLW3R0hYtbdHSFi1t0dIWLW3R0hYt'
 'bdHSVrW0VS1tVUtb1dKW+JTxy/Pb85f2Q8YVlA5odUCnDmjLjZo7oEsHdO2Abh3QvQFKR1F0FEVHUXQURUdRdBRFR1F0FEVHUXQU'
 'VR1FVUdR1VFUdRQlPkz86vbhvf0s8T2TBmY1MKcGZsc9mhuYSwNzbWBuDczdZ9LQEQ0d0dARDR3R0BENHdHQEQ0d0dARDR1VQ0fV'
 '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'
 'CZtM2MmEqXdzMWGrCdtM2C7CMAvALACzAMwCMAvALACzAMwCMAvALKDMAsosoMwCyiygzALijf6L89fav0S7ZiGySmRNIuskssz7'
 'uIisVWRtImv3WIjeI3qP6D2i94jeI3qP6D2i94jeI3pfovclel+i9yV6X6L38d7+5fnt+UtnbV+h8FDloSYPdfJQ4h1cPNTqoTYP'
 'tWsoPNvxbMezHc92PNvxbMezHc92PNvxbC/P9vJsL8/28mwvz/Z4O//q9uG9s5y/J6GRSiNNGumkkbx7t2ikVSNtGmm3SGiOozmO'
 '5jia42iOozmO5jia42iOozlemuOlOV6a46U5Xprj+Q5+fP3u5s0fHi+vnEX8FIeLKxc3ubiTi5Pv7OLiVhe3ubhdxeFWgVsFbhW4'
 'VeBWgVsFbhW4VeBWgVtFuVWUW0W5VZRbRblVxE8Bvz7fPTjfiX9PQiOVRpo00kkjefdu0UirRto00m6R0BxHcxzNcTTH0RxHcxzN'
 'cTTH0RxHc7w0x0tzvDTHS3O8NMfjHfyb25s3L53PA7tC4aHKQ00e6uShxDu4eKjVQ20eatdQeLbj2Y5nO57teLbj2Y5nO57teLbj'
 '2V6e7eXZXp7t5dlenu35dr6/vL95Jb0F/AkME1YmbDJhJxOm3s3FhK0mbDNhuwjDLACzAMwCMAvALACzAMwCMAvALACzgDILKLOA'
 'Mgsos4AyC4g3+ov7u3evnX1+hcJDlYeaPNTJQ4l3cPFQq4faPNSuofBsx7Mdz3Y82/Fsx7Mdz3Y82/Fsx7O9PNvLs70828uzvTzb'
 'he18eXh8db67tTb0Exwurlzc5OJOLk6+s4uLW13c5uJ2FYdbBW4VuFXgVoFbBW4VuFXgVoFbBW4V5VZRbhXlVlFuFeVWET8F/Pbx'
 'zaP1d1euWYisElmTyDqJLPM+LiJrFVmbyNo9FqL3iN4jeo/oPaL3iN4jeo/oPaL3iN6X6H2J3pfofYnel+h9vLe/+PD+/MeX54u0'
 'uv8Gh4srFze5uJOLk+/s4uJWF7e5uF3F4VaBWwVuFbhV4FaBWwVuFbhV4FaBW0W5VZRbRblVlFtFuVUYTwHah4xesxBZJbImkXUS'
 'WeZ9XETWKrI2kbV7LETvEb1H9B7Re0TvEb1H9B7Re0TvEb0v0fsSvS/R+xK9L9H7fG9//Pb+/Vnb3E9oqLRSaZNKO6k0954uKm1V'
 'aZtK200aaguoLaC2gNoCaguoLaC2gNoCaguoLZTaQqktlNpCqS2U2oKz62+s37E/paHSSqVNKu2k0tx7uqi0VaVtKm03aagtoLaA'
 '2gJqC6gtoLaA2gJqC6gtoLZQagultlBqC6W2UGoL8a7/3RefKlv+Ow4SpyTOJHFOEse6X4vEWSXOJnF2h4PkM5LPSD4j+YzkM5LP'
 'SD4j+YzkM5LPJflcks8l+VySzyX5nO/T15fz7VvnO+drFiKrRNYksk4iy7yPi8haRdYmsnaPheg9oveI3iN6j+g9oveI3iN6j+g9'
 'ovclel+i9yV6X6L3JXof7+3f397cvT5/8tnlm4ez9ZPvv8ekgVkNzKmBeWpgdtz3pYG5NjC3BubuM2noiIaOaOiIho5o6IiGjmjo'
 'iIaOaOiIho6qoaNq6KgaOqqGjqqho/w55C9/fnVx/uL7FQoPVR5q8lAnDyXewcVDrR5q81C7hsKzHc92PNvxbMezHc92PNvxbMez'
 'Hc/28mwvz/bybC/P9vJsz7fzx2/vX34lrecrFiKrRNYksk4iy7yPi8haRdYmsnaPheg9oveI3iN6j+g9oveI3iN6j+g9ovclel+i'
 '9yV6X6L3JXof7+2Pf7r//z4cPV7bVyg8VHmoyUOdPJR4BxcPtXqozUPtGgrPdjzb8WzHsx3Pdjzb8WzHsx3Pdjzby7O9PNvLs708'
 '28uzfWQ7//Pn//yrv/7/Pn1893C5/oPu9+/u//DNOIGYUDFhigmnmDDHhCUmrDFhiwl7SiB2kthJYieJnSR2kthJYieJnSR2ktjJ'
 'ip2s2MmKnazYyYqdrGEn042V7qt0W6W7Kt1U6Z5Kt1S6o9INle6ndDuluyndTOleSrdSupPSjZTuo3Qbpbso3UTpHkq3ULqD0g0U'
 '7J/Pbu5eBevnapxsvLLxKRs/ZePhlV+y8TUb37LxPRons47MOjLryKwjs47MOjLryKwjs47Musqsq8y6yqyrzLrKrBvbMo8fv311'
 'Tr7PeUogJlRMmGLCKSbk92KJCWtM2GLCnhKInSR2kthJYieJnSR2kthJYieJnSR2smInK3ayYicrdrJiJ4d21g+/ur88+RvFIYGY'
 'UDFhigmnmJDfiyUmrDFhiwl7SiB2kthJYieJnSR2kthJYieJnSR2ktjJip2s2MmKnazYyYqdHNtZ33x9GV9X3w2TDFcyPCXDp2Q4'
 'utpLMrwmw1syvAfDJIaRGEZiGIlhJIaRGEZiGIlhJIaRGFaJYZUYVolhlRhWiWFjG+PDzdU/QUvGycYrG5+y8VM2Hl75JRtfs/Et'
 'G9+jcTLryKwjs47MOjLryKwjs47MOjLryKyrzLrKrKvMusqsq8y6oS3zo+u/ghZME01XND1F06doOrvmSzS9RtNbNL0n00SuEblG'
 '5BqRa0SuEblG5BqRa0SuEblWkWsVuVaRaxW5VpFrQ7vkx+8e7pNtcj1POF/h/BTOn8L59Pov4fwazm/h/J7NE/pH6B+hf4T+EfpH'
 '6B+hf4T+EfpH6F+F/lXoX4X+Vehfhf4N7Z+f3L69O7/9MthATwnEhIoJU0w4xYT8XiwxYY0JW0zYUwKxk8ROEjtJ7CSxk8ROEjtJ'
 '7CSxk8ROVuxkxU5W7GTFTlbs5NjOupzfJu9ku54nnK9wfgrnT+F8ev2XcH4N57dwfs/mCf0j9I/QP0L/CP0j9I/QP0L/CP0j9K9C'
 '/yr0r0L/KvSvQv+G9s9PLzfJ+rkaJxuvbHzKxk/ZeHjll2x8zca3bHyPxsmsI7OOzDoy68isI7OOzDoy68isI7OuMusqs64y6yqz'
 'rjLrhrbMz27fffg6eqfBUwIxoWLCFBNOMSG/F0tMWGPCFhP2lEDsJLGTxE4SO0nsJLGTxE4SO0nsJLGTFTtZsZMVO1mxkxU7Obaz'
 '7sNfJj0BkAIqBUwp4JQC4ruwpIA1BWwpYA8BpCaSmkhqIqmJpCaSmkhqIqmJpCaSmlipiZWaWKmJlZpYqYlDm+nnl3AzPQGQAioF'
 'TCnglALiu7CkgDUFbClgDwGkJpKaSGoiqYmkJpKaSGoiqYmkJpKaWKmJlZpYqYmVmlipiUOb6Rfnr6N3gF/PE85XOD+F86dwPr3+'
 'Szi/hvNbOL9n84T+EfpH6B+hf4T+EfpH6B+hf4T+EfpXoX8V+lehfxX6V6F/Q/vnl+e35y/H18/VONl4ZeNTNn7KxsMrv2Tjaza+'
 'ZeN7NE5mHZl1ZNaRWUdmHZl1ZNaRWUdmHZl1lVlXmXWVWVeZdZVZN7RlfnV79SGzwTTRdEXTUzR9iqaza75E02s0vUXTezJN5BqR'
 'a0SuEblG5BqRa0SuEblG5BqRaxW5VpFrFblWkWsVuTa2Sx5fv7t584fHy6vxhfIUQY6oHDHliFOOEO7IkiPWHLHliD1GkNtJbie5'
 'neR2kttJbie5neR2kttJbmfldlZuZ+V2Vm5n5XYObbNfn+8exr8z+n6aaLqi6SmaPkXT2TVfouk1mt6i6T2ZJnKNyDUi14hcI3KN'
 'yDUi14hcI3KNyLWKXKvItYpcq8i1ilwb2iW/ub1583L8719fjZONVzY+ZeOnbDy88ks2vmbjWza+R+Nk1pFZR2YdmXVk1pFZR2Yd'
 'mXVk1pFZV5l1lVlXmXWVWVeZdWNb5v7y/ib5nO0nAFJApYApBZxSQHwXlhSwpoAtBewhgNREUhNJTSQ1kdREUhNJTSQ1kdREUhMr'
 'NbFSEys1sVITKzVxaDO9uL9793p8L12Nk41XNj5l46dsPLzySza+ZuNbNr5H42TWkVlHZh2ZdWTWkVlHZh2ZdWTWkVlXmXWVWVeZ'
 'dZVZV5l1g1vm8vD46nx3m2yaJwhyROWIKUeccoRwR5YcseaILUfsMYLcTnI7ye0kt5PcTnI7ye0kt5PcTnI7K7ezcjsrt7NyOyu3'
 'c2ib/fbxzWPy70+v5wnnK5yfwvlTOJ9e/yWcX8P5LZzfs3lC/wj9I/SP0D9C/wj9I/SP0D9C/wj9q9C/Cv2r0L8K/avQv6H988WH'
 '9+c/vjxfghX0NwhyROWIKUeccoRwR5YcseaILUfsMYLcTnI7ye0kt5PcTnI7ye0kt5PcTnI7K7ezcjsrt7NyOyu3c3SbRR8OcT1P'
 'OF/h/BTOn8L59Pov4fwazm/h/J7NE/pH6B+hf4T+EfpH6B+hf4T+EfpH6F+F/lXoX4X+Vehfhf6N7Z+P396/P0cb6AmBmFAxYYoJ'
 'p5iQ34slJqwxYYsJe0ogdpLYSWIniZ0kdpLYSWIniZ0kdpLYyYqdrNjJip2s2MmKnRzfWTfJ76CeEogJFROmmHCKCfm9WGLCGhO2'
 'mLCnBGIniZ0kdpLYSWIniZ0kdpLYSWIniZ2s2MmKnazYyYqdrNjJoZ31uy8+Hd5W380SzFYwOwWzp2A2uc5LMLsGs1swu4/PEnhF'
 '4BWBVwReEXhF4BWBVwReEXhF4FUFXlXgVQVeVeBVBV6N7YXXl/Pt2/HvZK7nCecrnJ/C+VM4n17/JZxfw/ktnN+zeUL/CP0j9I/Q'
 'P0L/CP0j9I/QP0L/CP2r0L8K/avQvwr9q9C/of3z+9ubu9fnTz67fPMQfXb43+MgcUriTBLnJHGs+7VInFXibBJndzhIPiP5jOQz'
 'ks9IPiP5jOQzks9IPiP5XJLPJflcks8l+VySz2P79C9/fnUZ/4t6V+Nk45WNT9n4KRsPr/ySja/Z+JaN79E4mXVk1pFZR2YdmXVk'
 '1pFZR2YdmXVk1lVmXWXWVWZdZdZVZt3Ylvn47f3Lr4I1czVPOF/h/BTOn8L59Pov4fwazm/h/J7NE/pH6B+hf4T+EfpH6B+hf4T+'
 'EfpH6F+F/lXoX4X+Vehfhf4N7Z+Pf7pPPp7vapxsvLLxKRs/ZePhlV+y8TUb37LxPRons47MOjLryKwjs47MOjLryKwjs47Musqs'
 'q8y6yqyrzLrKrHu6ZX78eLl/93B++Ov/yY+/+OdP//l///Lmzf1/enN38399ffPyr//x08d3D1d/3+Hu/HB+9hyDczU4Nw3OnQbn'
 '5sG5ZXBuHZzbBuf2sTkGfWHQFwZ9YdAXBn1h0BcGfWHQFwZ9YdCXGvSlBn2pQV9q0Jd6ji+f3dy9GnjZvRpjbKzGxqaxscFLMo+N'
 'LWNj69jYNja2D40xZgljljBmCWOWMGYJY5YwZgljljBmCWOW1JglNWZJjVlSY5Y87+X18eO3r84jD7ZPJxmerOHJaXhy/ArNw5PL'
 '8OQ6PLkNT+6jkww7xLBDDDvEsEMMO8SwQww7xLBDDDvEsEM17FANO1TDDtWwQ896pf7hV/eXJ3/TZHCyhien4cnxr3MenlyGJ9fh'
 'yW14ch+dfNbr7dPJYYcYdohhhxh2iGGHGHaIYYcYdohhh2rYoRp2qIYdqmGHnvd6+83Xl2c/FP/PIUaGamRoGhkauhDzyNAyMrSO'
 'DG0jQ/vAECNGMGIEI0YwYgQjRjBiBCNGMGIEI0YwYkSNGFEjRtSIETVixPNeLD/cXL33b2SMsbEaG5vGxgYvyTw2toyNrWNj29jY'
 'PjTGmCWMWcKYJYxZwpgljFnCmCWMWcKYJYxZUmOW1JglNWZJjVnyrJfXH13/O9iBKYamamhqGpoauxrz0NQyNLUOTW1DU/vIFENu'
 'MOQGQ24w5AZDbjDkBkNuMOQGQ24w5EYNuVFDbtSQGzXkxrNeRX/87uF+5HX0eo7BuRqcmwbnRq/LPDi3DM6tg3Pb4Nw+NsegLwz6'
 'wqAvDPrCoC8M+sKgLwz6wqAvDPpSg77UoC816EsN+vKs192f3L69O7/9cuCV9+kkw5M1PDkNT45foXl4chmeXIcnt+HJfXSSYYcY'
 'dohhhxh2iGGHGHaIYYcYdohhhxh2qIYdqmGHatihGnboea/Ul/Pbq89dGZpjcK4G56bBudHrMg/OLYNz6+DcNji3j80x6AuDvjDo'
 'C4O+MOgLg74w6AuDvjDoC4O+1KAvNehLDfpSg74863X3p5ebkZfdqzHGxmpsbBobG7wk89jYMja2jo1tY2P70BhjljBmCWOWMGYJ'
 'Y5YwZgljljBmCWOWMGZJjVlSY5bUmCU1ZsmzXl5/dvvuw9dDv0J7OsnwZA1PTsOT41doHp5chifX4clteHIfnWTYIYYdYtghhh1i'
 '2CGGHWLYIYYdYtghhh2qYYdq2KEadqiGHXreK/X94E+KnwwyOlijg9Po4PDFmUcHl9HBdXRwGx3cBwcZNYdRcxg1h1FzGDWHUXMY'
 'NYdRcxg1h1FzatScGjWnRs2pUXOe9YL888vgC/KTQUYHa3RwGh0cvjjz6OAyOriODm6jg/vgIKPmMGoOo+Ywag6j5jBqDqPmMGoO'
 'o+Ywak6NmlOj5tSoOTVqzrNekH91e/VXLgemGJqqoalpaGrsasxDU8vQ1Do0tQ1N7SNTDLnBkBsMucGQGwy5wZAbDLnBkBsMucGQ'
 'GzXkRg25UUNu1JAbz3sVfXz97ubNHx4vr57/Uvp0lPHRGh+dxkeDyzSPjy7jo+v46DY+ug+PMm4T4zYxbhPjNjFuE+M2MW4T4zYx'
 'bhPjNtW4TTVuU43bVOM2Pesl/Nfnu4fnPwh/P8XQVA1NTUNTY1djHppahqbWoaltaGofmWLIDYbcYMgNhtxgyA2G3GDIDYbcYMgN'
 'htyoITdqyI0acqOG3HjWq+hvbm/evHz+H264GmNsrMbGprGxwUsyj40tY2Pr2Ng2NrYPjTFmCWOWMGYJY5YwZgljljBmCWOWMGYJ'
 'Y5bUmCU1ZkmNWVJjljzr5fXF/d27189/Sr0aY2ysxsamsbHBSzKPjS1jY+vY2DY2tg+NMWYJY5YwZgljljBmCWOWMGYJY5YwZglj'
 'ltSYJTVmSY1ZUmOWPPPl9fLw+Op8dzvyEvtklPHRGh+dxkeDyzSPjy7jo+v46DY+ug+PMm4T4zYxbhPjNjFuE+M2MW4T4zYxbhPj'
 'NtW4TTVuU43bVOM2Pesl/LePbx5H/mXG9RyDczU4Nw3OjV6XeXBuGZxbB+e2wbl9bI5BXxj0hUFfGPSFQV8Y9IVBXxj0hUFfGPSl'
 'Bn2pQV9q0Jca9OVZr7tffHg/9G+Or+cYnKvBuWlwbvS6zINzy+DcOji3Dc7tY3MM+sKgLwz6wqAvDPrCoC8M+sKgLwz6wqAvNehL'
 'DfpSg77UoC/Pe939+O399x/78k/DkwxP1vDkNDw5foXm4clleHIdntyGJ/fRSYYdYtghhh1i2CGGHWLYIYYdYtghhh1i2KEadqiG'
 'Haphh2rYoee/Ut+M/Gzi6STDkzU8OQ1Pjl+heXhyGZ5chye34cl9dJJhhxh2iGGHGHaIYYcYdohhhxh2iGGHGHaohh2qYYdq2KEa'
 'duhZr9S//8ufX12e/ya2qzHGxmpsbBobG7wk89jYMja2jo1tY2P70BhjljBmCWOWMGYJY5YwZgljljBmCWOWMGZJjVlSY5bUmCU1'
 'ZsnzXl7/+sI88ulu13MMztXg3DQ4N3pd5sG5ZXBuHZzbBuf2sTkGfWHQFwZ9YdAXBn1h0BcGfWHQFwZ9YdCXGvSlBn2pQV9q0Jdn'
 've5+/NP9yN9fuBqbxsYG/0fOY2PL2Ng6NraNje1DY896+bsaY2xszBLGLGHMEsYsYcwSxixhzBLGLKkxS2rMkhqzpMYs+Xe84F3+'
 'Onj7f/519F8/2O3+7u39x/9695f/8u717c2/84nzfwGoFDClgPgazClgSQFrCthSwB4CSEX6d7wq/y8AqYmkJpKaSGoiqYmkJpKa'
 'SGpipSZWamKlJlZq4jP3wi8f/3h+/+71/f/29f2b+8vgbvgHkDIgkwFRrslsQBYDshqQzYDsAgRDtmfukH8AMYzFMBbDWAxjMYzF'
 'MBbDWAxjyzC2DGPLMLYMY5+5d371+Iebu8Fkns4m587B7BLMrsHsFszu47PPdP7pLMFsBbOBV8/3+XHw6enJaI2PTuOjwdc6j48u'
 '46Pr+Og2ProPjzKuBIyPjtvEuE2M28S4TYzbxLhNjNvEuE01blON21TjNtW4Tc98Hf71+cP9+9ubl69vP7ncvLq9f3u+e/vNgJX/'
 'mDNLnEXirBJnkzi7w3mm4/+Yg8QpiTNJnOf6/PHb+6/v7wafUf7NeGXjUzYefu1zNr5k42s2vmXjezROpg1k45l1ZNaRWUdmHZl1'
 'ZNaRWUdmXWXWVWZdZdZVZt0zX+c/H3+N/3z89f3z8df2z8df1z8ff03/fPz1/PPx1/LPx1/HPx9/Df98/PX78/HX7s/HX7c/H3/N'
 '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'
 'f5YAGKeAEQEjAUYGjDLd6G+7HQOoUwHqdHzPrS7O/se3Z9+6k5//8+9+/T9+9Us53Z+a/r/1Lb3/g/QuPW1b+nrWdN/K1o+7s7L1'
 '0345k7d7cfNnfrW48WPvzSvtXtz6sV8vbv3YO5Mee9Y1f9inda2f89WsvL6VzZ/1ZWXjp301a6xrYetnfVnY+FG/mNHUubT14+4u'
 'bfzAe3Nsuhe3fujXi1s/9ut5H51Lmz/yztLGD/x6SkLfytaPu7Oy8dPuPU3evbj1M79e3Pqx1/21/OXTpN1rGz/zl08l9q5t/cyv'
 '1jZ+5ldPc3UtbP20LwtbP+reMy/9q5s/9OvVjZ/81TMCXQtbP+/LwsaP+voO676VrZmv7zDtW9n6X9DOyuZP++U9eP2r2z/1q9WN'
 'n/yL+5Q6l7Z+5t2ljR/4i/s6Ope2fuDdpa0f+Mtr392Lmz/0q8U9H3vZWRp7V7z6Fzd+7NdXUfpWtn7gnZWtn/b1mefOpc2fd2dp'
 '4wd+fb6ub2Xrx91ZOf7T+pPuk09fLm34vHtLGz9w18mnL1a2ftyuk08PKztPPu0vbv7MnSeftot7Tz7tL2792L0nnx4Wt598erWu'
 '+cO2n3x6WNdz8umLlc2ftefk03Zlz8mn1wtbP2vPyaftwr6TT18ubf24fSeftkt7Tz7tL2790L0nnx4Wd518+nJp80fuOvm0Xdp1'
 '8umLla0ft+vk03Zl78mn/cWtn7n35NPD4nV/LXeefNpf2/iZO08+7a1t/cydJ5+2a3tOPr1e2Pppe04+PSzsPfl0YHXzh+49+bRd'
 '3XPy6fXC1s/bc/Jpu7Dr5NMXK1szu04+fbGy9b+grpNPjys7Tz4dWN3+qTtPPm1X9518+nJp62fuO/m0Xdp38unLpa0fuO/k08PS'
 'zpNP+4ubP3TnyaeXxcvO0ug9+XRgcePH7jr59MXK1g/cdfLpYWXXyacvlzZ/3q6TT9ulXSefvljZ+nEPnXz61Z/+eH8E/Kc//jyJ'
 'Pzn9+W+37+f6+rf//vXtf/3281//+Jtf//Jn/+3En8jJ4//896cb7dZX6zcfpxgRMBJgZMAo0437G+0mGw4wBDA8YATAOF6nv/nT'
 'v/3iz3/8zddf/f7r3339h0cn3P2jsd7HORFyEuRkyCmMM6IHxjkOcgRyPOQEyDlez7/90z//8rePy+PdPxrbobo8Tluepi3P05aX'
 'SctHVHh1uZu2XKYt99OWh2nLR1Xdnx5Xy0nuqNnB1XHS6jRpdZ60ukxZPa5cB1e7Satl0mo/aXWYtPp4rf3uF3/5+s+//uW/PADJ'
 'NR9vHAHiVCBNBfJUoEwERtTuEcBNBWQq4KcCYSowphJv//Pr33/9tG07J+21XBfiZCFNFvJkoUwVRhV0XXCTBZks+MlCmCwcr8md'
 '1d41H/7WVsdJq9Ok1XnS6jJl9Yjqra12k1bLpNV+0uowafXxWvv91//6m1/84fe/eNzBo2s+8D0mxMlCmizkyUKZKoyo4GOCmyzI'
 'ZMFPFsJkYVRN/vYXT78En3fvlpIeXh6nLU/Tludpy8uk5eNqeHi5m7Zcpi3305aHacvHVN3OOTeR9qKtLI/Tlqdpy/O05WXS8lFF'
 'W1nupi2Xacv9tOVh2vLjVffnX/zhd7++/b/uzxnf/Rb804vUfBwxVoqYlDApY1KhpBFlP1ZymCSY5DEpYNKIGv/1L3/7m50D9rv/'
 'pLlNjhFxOpGmE3k6USYTY3rgGOGmEzKd8NOJMJ04Xp1/+cW//B9f/+u///rr3a8V8c0HM+OcCDkJcjLkFMYZUf7jHAc5AjkecgLk'
 'HK/n2//86f/51788LD91zZt+dXmctjxNW56nLS+Tlo+o8OpyN225TFvupy0P05aPqLqdm6OcNF9krC6P05anacvztOVl0vIxRVtb'
 '7qYtl2nL/bTlYdryMVX3519//n//4+vf/OEv/+ejciqxvXaPKxFREqJkRCmEMqq8jysOUQRRPKIERKnX7sMclA+rxfufLS6Wb68W'
 'l+eb9Yert6uH+/jcST5xI9ugiYoclTgqc1TBqCP90UQ5jhKO8hwVOGp8tV9/c331/smJ9xOKS1fX1J0IOQlyMuQUxmlok7rjIEcg'
 'x0NOgJzR9fxmsXm/vrr5ePbQX5LdaezpiyNOhJwEORlyCuOM74sjjoMcgRwPOQFyxtfz8vbT2beL5w67+6XtXOrqjGNSxKSESRmT'
 'CiU19MgxyWGSYJLHpIBJ42t8tbh4/CY6ie6k68iqYkTASICRAaNMNxo6YdhwgCGA4QEjAEZLnd5+Wr/Z3CwfpOSCSOqs+LoUMSlh'
 'UsakQklN/VCXHCYJJnlMCpjUWOPfLDbnN1tJvLjo+7ulIkVMSpiUMalQUmu3VCSHSYJJHpMCJjXW+N3v+rOXn/VpO8Ggq1mGoUhB'
 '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'
 '95EDac40TUzTvGma2l7y9XNSVt5H9pKiWVIyS8pmScUqSW/P2EtyZkliluTNktT2iN+vz98uNt8vHo5uivI+cTAtmqYl07RsmlYs'
 '0/T2joNpzjRNTNO8aZrmXnLx8M4xd6K/kXwRFe2ikl1UtosqZlGqO8cXUc4uSuyivF2U4m7xdKHXOfXd4suoaBeV7KKyXVQxi9Lc'
 'Lb6McnZRYhfl7aLUdos/LzYPTy2tv/rd4ub6MVX7Smw1Nc6SmmZJzbOkljlS9fabaqqbJVVmSfWzpOrtTavlxdvn07ruVHtTOhgX'
 'beOSbVy2jSumcYo7zsE4ZxsntnHeNk5tV/nL4uGFQneJz0dZ2teDK5lxhsw0Q2aeIbPYZ+rtOZVMN0OmzJDpZ8hU24du//PxDWf/'
 '7UT7yGY/KtpFJbuobBdVzKL0dpT9KGcXJXZR3i5Kb7f4r6fHCJ32I337UdEuKtlFZbuoYhaluFvsRTm7KLGL8nZRirvFh9XnH9+v'
 '325uPj4kevVNYyAxmicm88RsnlisEzX3lYFEZ54o5onePHH0nnN5/e7NcnMg72pvsNDOX3D23RK0o6KdFO2saBc9+77J1WynaIui'
 '7RXtgNojhw0ZJ0bzxGSemM0Ti3UivDeMHDxknCjmid48UXHPqQ8gmiE1zpKaZknNs6SWOVI196L6MKIZUmWWVD9LquLedHAokV1Y'
 'tAxLlmHZMqwYhmnuMgcHFNmFiWWYtwzT3UH2BhWZZUXDrGSYlQ2zil2W8t6xN7TILEsMs7xhluK+MTC8yDIu2sYl27hsG1dM4zR3'
 'koFBRpZxYhvnbeNUd5XDA41M86JxXjLOy8Z5xTZPd285PNzINE+M87xxnuL+cmjIkVlWNMxKhlnZMKvYZWnuI4cGHplliWGWN8xS'
 '3DeGBh+Z5kXjvGScl43zim2e5n4yNATJNE+M87xxnu7+sj8MyS4sWoYly7BsGVYMw5R3k/3BSHZhYhnmLcNUd5ADA5LswqJlWLIM'
 'y5ZhxTBMdwc5MCzJLkwsw7xlmOIOcmxo0iy5cabcNFNunim3zJOruQcdG6A0S67MlOtnytXcr4YGKdkGRuvAZB2YrQOLcaDqLjQ0'
 'VMk2UKwDvXWg4k5TH640Q2qcJTXNkppnSS1zpGruQ/VBSzOkyiypfpZUxb3p4MAlu7BoGZYsw7JlWDEM09xlDg5fsgsTyzBvGaa5'
 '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'
)

def check_baseline_412(rows):
 import base64,zlib
 expected={tuple(k) for k in json.loads(zlib.decompress(base64.b64decode(BASELINE_412)))}
 actual={(r['source'],r['code'],r['country'],r['year'],r['unit']) for r in rows}
 if len(actual)!=len(rows): raise RuntimeError('Duplikaty kluczy danych')
 missing=expected-actual
 if missing: raise RuntimeError(f'Utrata pokrycia 4.1.2: {len(missing)} kluczy; przykłady: {sorted(missing)[:10]}')
 print('Pokrycie 4.1.2 zachowane:',len(expected),flush=True)

# WHO GHO OData pilot; no third-party dependencies.
WHO_BASE='https://ghoapi.azureedge.net/api/'
WHO_SERIES={
 'WHOSIS_000001':('Oczekiwana długość życia przy urodzeniu — WHO','lata','Demografia',('life expectancy at birth',)),
 'NCDMORT3070':('Ryzyko zgonu między 30. a 70. rokiem życia z powodu chorób sercowo-naczyniowych, nowotworów, cukrzycy lub przewlekłych chorób oddechowych — WHO','%','Choroby przewlekłe',('30','70','probability')),
 'SDGSUICIDE':('Współczynnik zgonów samobójczych — surowy, WHO','na 100 000 osób','Zdrowie psychiczne',('suicide','crude')),
}
def who_request(req):
 for attempt in range(3):
  try:
   with urllib.request.urlopen(req,timeout=45) as response:
    target=urllib.parse.urlsplit(response.geturl())
    if target.scheme!='https' or target.netloc!='ghoapi.azureedge.net': raise ValueError('WHO: przekierowanie poza host')
    raw=response.read()
    try: return json.loads(raw)
    except ValueError as exc: raise ValueError(f'WHO: niepoprawny JSON; HTTP {response.status}; Content-Type={response.headers.get("Content-Type")}; bytes={len(raw)}; URL={req.full_url}; body={raw[:4000]!r}') from exc
  except urllib.error.HTTPError as exc:
   body=exc.read(8192).decode('utf-8',errors='replace')
   message=f'WHO HTTP {exc.code} {exc.reason}; Content-Type={exc.headers.get("Content-Type")}; URL={req.full_url}; body={body}'
   print(message,flush=True)
   if exc.code not in (429,500,502,503,504) or attempt==2: raise RuntimeError(message) from exc
   delay=exc.headers.get('Retry-After','')
   time.sleep(min(60,max(2**(attempt+1),int(delay) if delay.isdigit() else 0)))
  except (urllib.error.URLError,TimeoutError) as exc:
   print(f'WHO transport; URL={req.full_url}; {exc}',flush=True)
   if attempt==2: raise
   time.sleep(2**(attempt+1))

def who_pages(path,params):
 url=WHO_BASE+path+'?'+urllib.parse.urlencode(params); seen=set(); result=[]
 for _ in range(100):
  p=urllib.parse.urlsplit(url)
  if p.scheme!='https' or p.netloc!='ghoapi.azureedge.net' or not p.path.startswith('/api/') or url in seen: raise ValueError('WHO: niedozwolona lub powtórzona strona')
  seen.add(url)
  req=urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'HealthDataAI/4.2.2','Accept-Encoding':'identity'})
  payload=who_request(req)
  if not isinstance(payload,dict) or not isinstance(payload.get('value'),list): raise ValueError('WHO: brak listy value')
  result.extend(payload['value']); nxt=payload.get('@odata.nextLink')
  if not nxt: return result
  url=urllib.parse.urljoin(url,nxt); time.sleep(.2)
 raise ValueError('WHO: przekroczony limit stron; niepełna seria')

def who_metadata(code):
 result=who_pages('Indicator',{'$filter':f"IndicatorCode eq '{code}'"})
 if len(result)!=1 or result[0].get('IndicatorCode')!=code: raise ValueError('WHO: brak jednoznacznych metadanych '+code)
 title=result[0].get('IndicatorName','')
 if not all(word in title.casefold() for word in WHO_SERIES[code][3]): raise ValueError('WHO: niezgodny tytuł '+repr(title))
 return title

def parse_who_date(value):
 value=re.sub(r'\.(\d+)(?=Z|[+-]\d{2}:\d{2}$|$)',lambda m:'.'+m.group(1).ljust(6,'0')[:6],value)
 return datetime.datetime.fromisoformat(value.replace('Z','+00:00'))


WHO_AGE={'WHOSIS_000001':None,'NCDMORT3070':'AGEGROUP_YEARS30-69','SDGSUICIDE':'AGEGROUP_YEARSALL'}

def who_batch(code,now,countries,title):
 name,unit,category,_=WHO_SERIES[code]
 filters="SpatialDimType eq 'COUNTRY' and TimeDimType eq 'YEAR' and TimeDim ge 2000 and (Dim1 eq 'SEX_BTSX' or Dim1 eq 'BTSX')"
 age=WHO_AGE[code]
 age_filter="Dim2 eq null and Dim2Type eq null" if age is None else f"Dim2Type eq 'AGEGROUP' and Dim2 eq '{age}'"
 filters+=" and ("+age_filter+") and Dim3 eq null and Dim3Type eq null"
 filters+=' and ('+' or '.join(f"SpatialDim eq '{c}'" for c in countries)+')'
 data=who_pages(code,{'$filter':filters})
 rows=[]; seen=set(); today=datetime.datetime.fromisoformat(now).date()
 for r in data:
  if r.get('IndicatorCode')!=code or r.get('SpatialDimType')!='COUNTRY' or r.get('TimeDimType')!='YEAR' or r.get('SpatialDim') not in countries: raise ValueError('WHO: niezgodny wymiar')
  if r.get('Dim1Type')!='SEX' or r.get('Dim1') not in ('SEX_BTSX','BTSX') or r.get('Dim2')!=age or r.get('Dim2Type')!=('AGEGROUP' if age else None) or any(r.get(k) not in (None,'') for k in ('Dim3','Dim3Type','DataSourceDim','DataSourceDimType')): raise ValueError('WHO: niejednoznaczne wymiary')
  year=r.get('TimeDim'); v=r.get('NumericValue')
  if type(year)!=int or not 2000<=year<today.year: continue
  if v is None: continue
  if type(v) not in (int,float) or not math.isfinite(v) or v<0 or (unit=='%' and v>100) or (unit=='lata' and v>130): raise ValueError('WHO: nieprawidłowa wartość')
  date=r.get('Date'); updated=parse_who_date(date) if isinstance(date,str) else None
  if updated is None or updated.date()>today: raise ValueError('WHO: brak prawidłowej daty rekordu')
  key=(r['SpatialDim'],year)
  if key in seen: raise ValueError('WHO: więcej niż jedna obserwacja dla kraju i roku')
  seen.add(key)
  method='WHO GHO; '+title+'; obie płcie; wiek: '+(age or 'bez dodatkowego wymiaru')+'; NumericValue; Date = znacznik rekordu API, nie data publikacji. '
  method+='Przedział niepewności (jeśli podano): '+str(r.get('Low'))+' / '+str(r.get('High'))+'. '+str(r.get('Comments') or '')
  rows.append(dict(code='WHO:'+code,name=name,unit=unit,category=category,country=countries[key[0]],year=year,value=v,source='WHO — GHO',url=WHO_BASE+code+'?'+urllib.parse.urlencode({'$filter':f"SpatialDim eq '{key[0]}' and TimeDim eq {year} and Dim1 eq '{r['Dim1']}' and ({age_filter}) and Dim3 eq null and Dim3Type eq null"}),updated=date,fetched=now,flag='',method=method))
 return rows

def who_rows(code,now,countries=None):
 countries=COUNTRIES if countries is None else countries
 if not countries or len(set(countries.values()))!=len(countries): raise ValueError('WHO: nieprawidłowa lista krajów')
 title=who_metadata(code)
 keys=list(countries); rows=[]; failures=[]; total=(len(keys)+1)//2
 for i in range(0,len(keys),2):
  batch={k:countries[k] for k in keys[i:i+2]}
  label=f'{code} partia {i//2+1}/{total} '+','.join(batch)
  try:
   part=who_batch(code,now,batch,title)
   counts={k:sum(r['country']==name for r in part) for k,name in batch.items()}
   print('WHO',label,'OK',counts,flush=True)
   missing=[k for k,n in counts.items() if not n]
   if missing: raise ValueError('Brak potwierdzonych obserwacji dla '+','.join(missing))
   rows.extend(part)
  except Exception as exc:
   failures.append(label+': '+str(exc)); print('WHO',label,'BŁĄD',str(exc),flush=True)
  time.sleep(.2)
 if failures: raise RuntimeError(f'WHO: {len(failures)}/{total} partii niepełnych; '+ ' | '.join(failures))
 if len({(r['code'],r['country'],r['year']) for r in rows})!=len(rows): raise ValueError('WHO: duplikaty między partiami')
 return rows


# 5.0.1 — regionalny adapter, wyłącznie oficjalne dane.
import datetime,json,math,time,urllib.request,urllib.parse,urllib.error
RG_BASE='https://bdl.stat.gov.pl/api/v1/'
RG_NFZ='https://apinfz.nfz.gov.pl/app-itl-api-pcus/'
RG_REGION='052610000000'
RG_NAMES={'buski','jędrzejowski','kazimierski','kielecki','konecki','opatowski','ostrowiecki','pińczowski','sandomierski','skarżyski','starachowicki','staszowski','włoszczowski','kielce'}
# id: (subject, official n1, API unit id, display unit, category, lowest requested level)
RG_SERIES={454186:('P3173','lekarze pracujący wg podstawowego miejsca pracy',26,'na 10 tys. ludności','Kadry medyczne',5),1204:('P1818','przychodnie ogółem',35,'obiekty','Przychodnie',5),63127:('P2452','szpitale',35,'obiekty','Szpitale',3),63129:('P2452','łóżka w szpitalach',1,'łóżka','Szpitale',3),10410:('P1799','domy pomocy społecznej',35,'obiekty','Zdrowie społeczne',5),10412:('P1799','miejsca (łącznie z filiami)',64,'miejsca','Zdrowie społeczne',5)}
def rg_get(base,path,params=()):
 url=base+path+('?' + urllib.parse.urlencode(params,doseq=True) if params else '')
 for attempt in range(3):
  try:
   req=urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Mozilla/5.0','Accept-Encoding':'identity'})
   with urllib.request.urlopen(req,timeout=45) as r: payload=json.load(r)
   time.sleep(.6)
   if not isinstance(payload,dict): raise ValueError('Oczekiwano obiektu JSON: '+url)
   return payload,url
  except urllib.error.HTTPError as e:
   msg=e.read(1500).decode('utf-8','replace')
   if e.code not in (429,500,502,503,504) or attempt==2: raise RuntimeError(f'HTTP {e.code}: {url}: {msg}') from e
   time.sleep(5*(attempt+1))
  except (urllib.error.URLError,TimeoutError):
   if attempt==2: raise
   time.sleep(5*(attempt+1))
def rg_gus(path,params=()):
 return rg_get(RG_BASE,path,list(params)+[('format','json'),('lang','pl')])
def rg_units():
 region,_=rg_gus('units/'+RG_REGION)
 if region.get('id')!=RG_REGION or region.get('level')!=3: raise ValueError('Niezgodny region GUS')
 # Identyfikatory z rzeczywistego archiwum 4.1.2; każdy potwierdzany przez API.
 units={}
 for ident in ('052615301000','052615302000','052615303000','052615204000','052615205000','052615261000','052615306000','052615207000','052615308000','052615309000','052615210000','052615211000','052615312000','052615313000'):
  x,_=rg_gus('units/'+ident)
  if x.get('id')!=ident or x.get('level')!=5: raise ValueError('Niezgodny powiat '+ident)
  units[ident]=x
 def norm(n):
  n=n.lower().strip().removeprefix('powiat ').removeprefix('m. ').removeprefix('miasto ')
  return n
 if len(units)!=14 or {norm(x['name']) for x in units.values()}!=RG_NAMES: raise ValueError('Niepotwierdzony komplet powiatów: '+str([(k,v['name']) for k,v in units.items()]))
 print('GUS POWIATY OK',[(k,v['name']) for k,v in units.items()],flush=True)
 return [region]+list(units.values())
def rg_metadata():
 for var,(subject,name,uid,unit,cat,level) in RG_SERIES.items():
  m,_=rg_gus('variables/'+str(var))
  if (m.get('id'),m.get('subjectId'),m.get('n1'),m.get('measureUnitId'))!=(var,subject,name,uid): raise ValueError('Zmiana definicji GUS '+str(var)+': '+str(m))
  print('GUS META OK',var,subject,name,'API:',m.get('measureUnitName'),'prezentacja:',unit,flush=True)
def rg_decode(d,url,area,ids,now,years):
 if d.get('unitId')!=area['id'] or d.get('unitName')!=area['name']: raise ValueError('Niezgodna jednostka danych '+area['id'])
 rows=[]; seen=set(); found=set()
 for s in d['results']:
  var=s['id']
  if var not in ids or var in found: raise ValueError('Nieoczekiwana seria GUS')
  found.add(var)
  subject,name,uid,unit,cat,_=RG_SERIES[var]
  if s.get('measureUnitId')!=uid: raise ValueError('Zmiana jednostki GUS '+str(var))
  updated=datetime.date.fromisoformat(s['lastUpdate'][:10]).isoformat()
  if updated>now[:10]: raise ValueError('Przyszła data aktualizacji GUS')
  valid=0
  for o in s['values']:
   year=int(o['year']); v=o.get('val'); attr=str(o.get('attrId'))
   if year not in years or (var,year) in seen: raise ValueError('Niezgodny rok lub duplikat')
   seen.add((var,year))
   if attr!='1' or v is None:
    print('GUS POMINIĘTO',area['name'],var,year,'attr',attr,flush=True); continue
   if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 or (var!=454186 and v!=int(v)): raise ValueError('Niewłaściwa wartość GUS')
   method=f'GUS BDL, {subject}, zmienna {var}; poziom {area["level"]}; attrId=1; CC BY 4.0; lastUpdate serii. '
   if var==454186: method+='Podgrupa P3173: lekarze na 10 tys. ludności; API measureUnitId=26 (osoba), jednostka prezentacji wg tytułu podgrupy. '
   if var==10412: method+='Miejsca w placówkach stacjonarnej pomocy społecznej, łącznie z filiami; nie tylko DPS. '
   rows.append(dict(code=f'GUS:REG:{var}:L{area["level"]}',name=name.capitalize(),unit=unit,category=cat,country=area['name']+' ['+area['id']+']',year=year,value=v,source='GUS',url=url,updated=updated,fetched=now,flag='BDL attrId=1',method=method)); valid+=1
  if not valid: raise ValueError('Brak poprawnych obserwacji '+str(var)+' '+area['name'])
  print('GUS OK',area['name'],var,valid,'brakujące lata:',sorted(set(years)-{r['year'] for r in rows if r['code']==f'GUS:REG:{var}:L{area["level"]}'}),flush=True)
 if found!=set(ids) or int(d['totalRecords'])!=len(found): raise ValueError('Niepełny zestaw zmiennych '+area['name'])
 return rows
def regional_rows(now):
 units=rg_units(); rg_metadata(); rows=[]
 years=list(range(2015,datetime.date.fromisoformat(now[:10]).year))
 for area in units:
  ids=[v for v,s in RG_SERIES.items() if area['level']<=s[-1]]
  d,url=rg_gus('data/by-unit/'+area['id'],[('var-id',v) for v in ids]+[('year',y) for y in years]+[('page-size',100)])
  rows.extend(rg_decode(d,url,area,ids,now,years))
 if len({(r['code'],r['country'],r['year']) for r in rows})!=len(rows): raise ValueError('Duplikaty regionalne')
 print('GUS REGIONALNY OK',len(rows),'obserwacji; 14 powiatów + region',flush=True)
 return rows

def rg_nfz_probe():
 # Słownik i próbki, bez publikacji surowych danych i bez wyciągania wniosków z pustej listy.
 def request(path,params):
  d,url=rg_get(RG_NFZ,path,dict(params,**{'api-version':'1.4','format':'json','page':1,'limit':25}))
  if not isinstance(d.get('data'),list) or not isinstance(d.get('meta',{}).get('count'),int): raise ValueError('Nieznany format NFZ '+url)
  return d,url
 total=0
 # Kontrola zapytania bez nazwy świadczenia, niezależna od słownika.
 for case in (1,2):
  q,u=request('queues',{'province':'13','case':case})
  print('NFZ KONTROLA BEZ NAZWY',case,'count',q['meta']['count'],'URL:',u,'PRÓBKA:',json.dumps(q['data'][:1],ensure_ascii=False),flush=True)
 for term in ('KARDIO','NEURO','ORTOP','OKULIST','ENDOKRYN','REZONANS'):
  d,url=request('benefits',{'name':term})
  print('NFZ SŁOWNIK',term,'liczba:',d['meta']['count'],'URL:',url,'DANE:',json.dumps(d['data'],ensure_ascii=False),flush=True)
  # Potwierdzone w diagnostyce /places: lista ciągów znaków. Inny format słownika wymaga osobnego sprawdzenia.
  if d['meta']['count']>len(d['data']): print('NFZ UWAGA: tylko pierwsza strona słownika',flush=True)
  names=[x for x in d['data'] if isinstance(x,str) and x.strip()]
  if len(names)!=len(d['data']): print('NFZ NIEZNANA STRUKTURA SŁOWNIKA',term,flush=True); continue
  for name in names[:3]:
   for case in (1,2):
    q,u=request('queues',{'province':'13','benefit':name,'case':case})
    count=q['meta']['count']; total+=count
    print('NFZ KOLEJKI',name,'case',case,'count',count,'URL:',u,'META:',json.dumps(q['meta'],ensure_ascii=False),'PRÓBKA:',json.dumps(q['data'][:1],ensure_ascii=False),flush=True)
 print('NFZ KONIEC; suma liczników zapytań (nie liczba placówek):',total,flush=True)
 if not total: print('NFZ NIEROZSTRZYGNIĘTE: brak niepustej próbki dla wybranych nazw',flush=True)


# HealthData AI 5.1 — NFZ ITL, osobny zbiór, nie rejestr wszystkich placówek.
import hashlib, unicodedata, re
MR_SOURCE='https://api.nfz.gov.pl/'
MR_BASE='https://apinfz.nfz.gov.pl/app-itl-api-pcus/'
MR_COUNTIES={'BUSKI','JĘDRZEJOWSKI','KAZIMIERSKI','KIELECKI','KONECKI','KIELCE','OPATOWSKI','OSTROWIECKI','PIŃCZOWSKI','SANDOMIERSKI','SKARŻYSKI','STARACHOWICKI','STASZOWSKI','WŁOSZCZOWSKI'}
MR_ACCESS=('toilet','ramp','car-park','elevator','automatic-door','wheelchairs','corridors','public-transport-lines','benefits-for-children','age-range')
def mr_norm(s):
 return ' '.join(unicodedata.normalize('NFC',str(s or '')).upper().split())
def mr_pages(case):
 rows=[]; seen=set(); total=None; page=1
 while True:
  d,url=rg_get(MR_BASE,'queues',{'province':'13','case':case,'api-version':'1.4','format':'json','page':page,'limit':25})
  m=d['meta']; data=d['data']; count=m['count']
  if type(count)!=int or count<=0 or int(m['page'])!=page or int(m['limit'])!=25 or not isinstance(data,list): raise ValueError('Nieprawidłowa strona NFZ '+url)
  if total is None: total=count
  if count!=total or len(data)!=min(25,total-len(rows)): raise ValueError('Zmiana liczby rekordów lub niepełna strona '+url)
  for item in data:
   a=item['attributes']; ident=item['id']
   if item.get('type')!='queue' or not ident or ident in seen or a.get('case')!=case: raise ValueError('Duplikat lub niezgodna kategoria '+url)
   if not str(a.get('teryt-place') or '').startswith('26') or mr_norm(a.get('county')) not in MR_COUNTIES: raise ValueError('Niepotwierdzona lokalizacja '+str(a.get('county'))+' '+str(a.get('teryt-place')))
   seen.add(ident); rows.append((item,url,m.get('date-modified')))
  if page==1 or page%10==0 or len(rows)==total: print('NFZ STRONA',case,page,'rekordy',len(rows),'/',total,flush=True)
  if len(rows)==total: break
  if page>=1000: raise ValueError('Limit bezpieczeństwa stron')
  page+=1
 return rows

def mr_build(records,now):
 sites={}; queues=[]; ids=set(); unresolved=0
 for item,url,stamp in records:
  a=item['attributes']; ident=item['id']; case=a['case']; key=(case,ident)
  if key in ids: raise ValueError('Duplikat kolejki')
  ids.add(key)
  # Konserwatywnie: komórka rejestrowa + adres; bez identyfikatora nie łączymy różnych wpisów.
  address=[mr_norm(a.get(k)) for k in ('teryt-place','locality','address')]
  reg=[mr_norm(a.get(k)) for k in ('registry-number','id-resort-part-VII','provider-code')]
  if all(reg+address): identity=['registry']+reg+address
  else: identity=['unresolved',str(case),ident]; unresolved+=1
  sid=hashlib.sha256(json.dumps(identity,ensure_ascii=False).encode()).hexdigest()
  loc=sites.setdefault(sid,{'id':sid,'identity_status':identity[0],'provider':a.get('provider'),'place':a.get('place'),'address':a.get('address'),'locality':a.get('locality'),'county':a.get('county'),'teryt':a.get('teryt-place'),'registry_number':a.get('registry-number'),'resort_VII':a.get('id-resort-part-VII'),'provider_code':a.get('provider-code'),'names':[],'benefits':[],'queue_ids':[],'coordinate_candidates':[]})
  for field,target in [('place','names'),('benefit','benefits')]:
   val=a.get(field)
   if val and val not in loc[target]: loc[target].append(val)
  loc['queue_ids'].append(str(case)+':'+ident)
  try:
   lat=float(a['latitude']); lon=float(a['longitude'])
   if math.isfinite(lat) and math.isfinite(lon) and 49.8<=lat<=51.4 and 19.5<=lon<=22.1 and [lon,lat] not in loc['coordinate_candidates']: loc['coordinate_candidates'].append([lon,lat])
  except (TypeError,ValueError,KeyError): pass
  # Pola terminów pozostają dosłowne; null nie oznacza 0 dni.
  queues.append({'id':ident,'site_id':sid,'case':case,'benefit':a.get('benefit'),'place':a.get('place'),'registration_phone':a.get('registration-phone'),'information_phone':a.get('information-phone'),'accessibility':{k:a.get(k) for k in MR_ACCESS},'dates':a.get('dates'),'statistics':a.get('statistics'),'many_places':a.get('many-places'),'source':MR_SOURCE,'url':url,'response_modified':stamp,'fetched':now})
 features=[]
 for s in sites.values():
  p=s.pop('coordinate_candidates'); s['coordinates']=p[0] if len(p)==1 else None
  s['coordinate_status']='NFZ niezweryfikowane' if len(p)==1 else 'konflikt' if p else 'brak'
  s['source']=MR_SOURCE
  # Podpowiedź do filtrowania, nie urzędowa klasyfikacja.
  names=' '.join(s['names']).upper(); s['type_hint']='oddział/klinika' if any(t in names for t in ('ODDZIAŁ','KLINIKA')) else 'poradnia/przychodnia' if any(t in names for t in ('PORADNIA','PRZYCHODNIA')) else 'inne/nieustalone'
  if s['coordinates'] is not None: features.append({'type':'Feature','geometry':{'type':'Point','coordinates':s['coordinates']},'properties':{'id':s['id'],'place':s['place'],'type_hint':s['type_hint'],'source':MR_SOURCE}})
 summary={'records':len(queues),'cases':{str(c):sum(q['case']==c for q in queues) for c in (1,2)},'site_groups':len(sites),'unresolved_records':unresolved,'mapped':len(features),'counties':sorted({s['county'] for s in sites.values()}),'missing_dates':sum(q['dates'] is None for q in queues)}
 print('NFZ PODSUMOWANIE',json.dumps(summary,ensure_ascii=False),flush=True)
 return {'source':MR_SOURCE,'fetched':now,'scope':'NFZ ITL 13, przypadki 1 i 2; grupy komórek i adresów, nie pełny RPWDL','summary':summary,'sites':list(sites.values()),'queues':queues}, {'type':'FeatureCollection','features':features}
def mr_import(now):
 return mr_build(mr_pages(1)+mr_pages(2),now)

BASELINE_501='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'
def check_baseline_501(rows):
 import base64,zlib
 expected={tuple(k) for k in json.loads(zlib.decompress(base64.b64decode(BASELINE_501)))}
 actual={(r["source"],r["code"],r["country"],r["year"],r["unit"]) for r in rows}
 if len(actual)!=len(rows) or not expected.issubset(actual): raise RuntimeError("Utrata danych 5.0.1 lub duplikaty: "+str(len(expected-actual)))
 print("BASELINE 5.0.1 OK",len(expected),flush=True)

# HealthData AI 5.2 — geokodowanie, bez zmiany tożsamości komórek NFZ.
import json, math, datetime, time, urllib.request, urllib.parse, urllib.error, re, unicodedata, pathlib, os
from collections import defaultdict, Counter
GEO_UUG='https://services.gugik.gov.pl/uug/'
GEO_SEED={'["2610011", "SKARŻYSKO-KAMIENNA", "SOKOLA 50"]': {'point': [20.8767225, 51.1265185], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+SOKOLA+50&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:09.376213+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "EKONOMII 4"]': {'point': [20.8700616, 51.0999476], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+EKONOMII+4&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:49.451881+00:00'}, '["2609011", "SANDOMIERZ", "FLISAKÓW 30"]': {'point': [21.7655059, 50.6673325], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+FLISAK%C3%93W+30&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:04.249323+00:00'}, '["2609011", "SANDOMIERZ", "ARMII KRAJOWEJ 3"]': {'point': [21.7329312, 50.682606], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+ARMII+KRAJOWEJ+3&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:22:55.611522+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "SZPITALNA 1"]': {'point': [20.8701548, 51.1261282], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+SZPITALNA+1&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:14.791677+00:00'}, '["2609044", "KOPRZYWNICA", "SZKOLNA 12"]': {'point': [21.5769914, 50.5897205], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=KOPRZYWNICA%2C+SZKOLNA+12&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:25.148786+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "1 MAJA 55"]': {'point': [20.8910189, 51.1166514], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+1+MAJA+55&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:42.764562+00:00'}, '["2611011", "STARACHOWICE", "ALEJA ŚWIĘTEGO JANA PAWŁA II 1"]': {'point': [21.0659919, 51.0334492], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=STARACHOWICE%2C+ALEJA+%C5%9AWI%C4%98TEGO+JANA+PAW%C5%81A+II+1&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:34.117908+00:00'}, '["2609034", "KLIMONTÓW", "NORWIDA 10"]': {'point': [21.4645772, 50.6555366], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=KLIMONT%C3%93W%2C+NORWIDA+10&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:19.055114+00:00'}, '["2609011", "SANDOMIERZ", "LEONA CIEŚLI 2"]': {'point': [21.7309533, 50.6860371], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+LEONA+CIE%C5%9ALI+2&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:06.004920+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "1 MAJA 65"]': {'point': [20.8924793, 51.1169837], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+1+MAJA+65&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:44.521665+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "ZIELNA 12"]': {'point': [20.8829773, 51.1191453], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+ZIELNA+12&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:18.124640+00:00'}, '["2610042", "SKARŻYSKO KOŚCIELNE", "IŁŻECKA 2A"]': {'point': [20.9126437, 51.1373734], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO+KO%C5%9ACIELNE%2C+I%C5%81%C5%BBECKA+2A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:24.179397+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "ST. MONIUSZKI 28"]': {'point': [20.8686031, 51.1205804], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+ST.+MONIUSZKI+28&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:12.894933+00:00'}, '["2609044", "KOPRZYWNICA", "SZKOLNA 8"]': {'point': [21.5762858, 50.5900419], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=KOPRZYWNICA%2C+SZKOLNA+8&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:26.846189+00:00'}, '["2609011", "SANDOMIERZ", "DŁUGA 8"]': {'point': [21.7560728, 50.6965435], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+D%C5%81UGA+8&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:02.616869+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "LEGIONÓW 104"]': {'point': [20.8563227, 51.102818], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+LEGION%C3%93W+104&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:54.823389+00:00'}, '["2609011", "SANDOMIERZ", "ROKITEK 41A"]': {'point': [21.7294544, 50.6801091], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+ROKITEK+41A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:12.710641+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "APTECZNA 7"]': {'point': [20.8576376, 51.1134602], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+APTECZNA+7&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:46.066387+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "SEZAMKOWA 23"]': {'point': [20.8703228, 51.1221693], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+SEZAMKOWA+23&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:04.121536+00:00'}, '["2609044", "KOPRZYWNICA", "RYNEK 10"]': {'point': [21.5843624, 50.5934756], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=KOPRZYWNICA%2C+RYNEK+10&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:22.925054+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "SOKOLA 50A"]': {'point': [20.8768518, 51.1263226], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+SOKOLA+50A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:11.162849+00:00'}, '["2609011", "SANDOMIERZ", "ADAMA MICKIEWICZA 51A/4"]': {'point': [21.7299232, 50.6884808], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+ADAMA+MICKIEWICZA+51A%2F4&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:22:53.869117+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "GÓRNICZA 3A"]': {'point': [20.8687021, 51.1186966], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+G%C3%93RNICZA+3A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:51.211042+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "APTECZNA 8A"]': {'point': [20.8562181, 51.1134451], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+APTECZNA+8A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:47.892780+00:00'}, '["2609011", "SANDOMIERZ", "PORTOWA 24B"]': {'point': [21.753086, 50.6642967], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+PORTOWA+24B&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:11.101515+00:00'}, '["2610011", "SKARŻYSKO-KAMIENNA", "SEZAMKOWA 14"]': {'point': [20.8727638, 51.1202675], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO-KAMIENNA%2C+SEZAMKOWA+14&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:02.228898+00:00'}, '["2610054", "SUCHEDNIÓW", "SPORTOWA 3"]': {'point': [20.8391772, 51.0374521], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SUCHEDNI%C3%93W%2C+SPORTOWA+3&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:30.456863+00:00'}, '["2609034", "KLIMONTÓW", "SANDOMIERSKA 61"]': {'point': [21.4601569, 50.6549448], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=KLIMONT%C3%93W%2C+SANDOMIERSKA+61&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:20.710946+00:00'}, '["2609022", "DWIKOZY", "SPÓŁDZIELCZA 9A"]': {'point': [21.7886204, 50.7374408], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=DWIKOZY%2C+SP%C3%93%C5%81DZIELCZA+9A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:17.587850+00:00'}, '["2609011", "SANDOMIERZ", "OBROŃCÓW WESTERPLATTE 4A"]': {'point': [21.7300542, 50.6893266], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+OBRO%C5%83C%C3%93W+WESTERPLATTE+4A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:09.429933+00:00'}, '["2610042", "SKARŻYSKO KOŚCIELNE", "KOŚCIELNA 16A"]': {'point': [20.911341, 51.1350045], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SKAR%C5%BBYSKO+KO%C5%9ACIELNE%2C+KO%C5%9ACIELNA+16A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:26.088206+00:00'}, '["2609011", "SANDOMIERZ", "DR ALEKSANDRA DOBKIEWICZA 8A"]': {'point': [21.7525176, 50.6959224], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SANDOMIERZ%2C+DR+ALEKSANDRA+DOBKIEWICZA+8A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:23:00.970752+00:00'}, '["2610054", "SUCHEDNIÓW", "EMILII PECK 9A"]': {'point': [20.8342755, 51.0468427], 'source': 'https://services.gugik.gov.pl/uug/', 'url': 'https://services.gugik.gov.pl/uug/?request=GetAddress&address=SUCHEDNI%C3%93W%2C+EMILII+PECK+9A&accuracy=1&exact_number=1', 'checked': '2026-12-09T11:24:28.968405+00:00'}}
GEO_CACHE=pathlib.Path('.healthdata-geo/cache-v1.json')
def geo_norm(value):
 return ' '.join(unicodedata.normalize('NFC',str(value or '')).upper().split())
def geo_street(value):
 return re.sub(r'^UL\.?\s+','',geo_norm(value))
def geo_key(s):
 return (geo_norm(s.get('teryt')),geo_norm(s.get('locality')),geo_street(s.get('address')))
def geo_valid(p):
 return isinstance(p,(list,tuple)) and len(p)==2 and all(type(x) in (int,float) and math.isfinite(x) for x in p) and 19.5<=p[0]<=22.1 and 49.8<=p[1]<=51.4
def geo_split(address):
 m=re.fullmatch(r'(.*?)\s*(\d+[A-Z]?(?:/\d+[A-Z]?)?)',address)
 return (m[1].strip(),m[2]) if m else None

def geo_2180(e,n):
 # Odwrotna projekcja Transverse Mercator, GRS80 / EPSG:2180; x=easting, y=northing.
 a=6378137.; f=1/298.257222101; e2=f*(2-f); ep=e2/(1-e2); k=.9993
 M=(n+5300000)/k; mu=M/(a*(1-e2/4-3*e2**2/64-5*e2**3/256)); e1=(1-math.sqrt(1-e2))/(1+math.sqrt(1-e2))
 p=mu+(3*e1/2-27*e1**3/32)*math.sin(2*mu)+(21*e1**2/16-55*e1**4/32)*math.sin(4*mu)+151*e1**3/96*math.sin(6*mu)+1097*e1**4/512*math.sin(8*mu)
 N=a/math.sqrt(1-e2*math.sin(p)**2); R=a*(1-e2)/(1-e2*math.sin(p)**2)**1.5; T=math.tan(p)**2; C=ep*math.cos(p)**2; D=(e-500000)/(N*k)
 lat=p-N*math.tan(p)/R*(D**2/2-(5+3*T+10*C-4*C*C-9*ep)*D**4/24+(61+90*T+298*C+45*T*T-252*ep-3*C*C)*D**6/720)
 lon=math.radians(19)+(D-(1+2*T+C)*D**3/6+(5-2*C+28*T-3*C*C+8*ep+24*T*T)*D**5/120)/math.cos(p)
 return [round(math.degrees(lon),7),round(math.degrees(lat),7)]
def geo_point(wkt):
 m=re.fullmatch(r'\s*(?:SRID=(2180|4326);)?POINT\s*\(\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s*\)\s*',str(wkt),re.I)
 if not m:return None
 srid,x,y=m.groups(); x,y=float(x),float(y)
 if srid=='4326':p=[x,y]
 elif srid in (None,'2180') and 100000<x<900000 and 100000<y<900000:p=geo_2180(x,y)
 else:return None
 return p if geo_valid(p) else None

def geo_candidates(payload):
 if not isinstance(payload,dict) or 'results' not in payload:raise ValueError('Nieznany format UUG: '+str(payload)[:500])
 r=payload['results']
 if r is None:return []
 if isinstance(r,dict):r=list(r.values())
 if not isinstance(r,list) or any(not isinstance(x,dict) for x in r):raise ValueError('Nieznana lista wyników UUG')
 return r

GEO_ALIASES={('2607011','OSTROWIEC ŚWIĘTOKRZYSKI','SZYMANOWSKIEGO'):'KAROLA SZYMANOWSKIEGO'}
def geo_match(payload,key):
 t,city,addr=key; split=geo_split(addr)
 if not split:return None
 street,num=split; canonical=GEO_ALIASES.get((t,city,street),street); matches=[]
 # Tylko jawnie wskazany przypadek numeru lokalu; wynik oznaczony jako punkt budynku.
 if key==('2609011','SANDOMIERZ','MICKIEWICZA 43/06'):num='43';canonical='ADAMA MICKIEWICZA'
 for r in geo_candidates(payload):
  rt=geo_norm(r.get('teryt')); rc=geo_norm(r.get('city')); rs=geo_street(r.get('street')); rn=geo_norm(r.get('number'))
  if len(rt) not in (6,7) or rt!=t[:len(rt)] or rc!=city or (rs!=canonical and not (key==('2609011','SANDOMIERZ','MICKIEWICZA 43/06') and rs=='MICKIEWICZA')) or rn!=num:continue
  point=geo_point(r.get('geometry_wkt'))
  if point and point not in matches:matches.append(point)
 return matches[0] if len(matches)==1 else None

def geo_fetch(key):
 t,c,a=key
 if key==('2609011','SANDOMIERZ','MICKIEWICZA 43/06'):a='MICKIEWICZA 43'
 query=(c+' '+a) if re.fullmatch(r'\d+[A-Z]?(?:/\d+[A-Z]?)?',a) else c+', '+a
 url=GEO_UUG+'?'+urllib.parse.urlencode({'request':'GetAddress','address':query,'accuracy':'1','exact_number':'1'})
 req=urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'HealthDataAI/5.2.1 (regional atlas)'})
 with urllib.request.urlopen(req,timeout=15) as res:
  if urllib.parse.urlsplit(res.geturl()).hostname!='services.gugik.gov.pl':raise ValueError('Przekierowanie poza GUGiK')
  raw=res.read(1000001)
 if len(raw)>1000000:raise ValueError('Za duża odpowiedź')
 return json.loads(raw),url

def geo_load_cache(path):
 try:
  d=json.loads(path.read_text(encoding='utf-8'));return d if isinstance(d,dict) else {}
 except (OSError,ValueError):return {}
def geo_save_cache(path,cache):
 path.parent.mkdir(parents=True,exist_ok=True); tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(cache,ensure_ascii=False,allow_nan=False),encoding='utf-8');tmp.replace(path)
def geo_enrich(registry,cache_path=GEO_CACHE,limit=60,fetch=geo_fetch,save=True):
 groups=defaultdict(list)
 for s in registry['sites']:groups[geo_key(s)].append(s)
 cache={**GEO_SEED,**geo_load_cache(cache_path)}; counts=Counter(); errors=0
 # NFZ współrzędne zachowane, lecz nie kopiowane automatycznie do innych komórek.
 ordered=sorted(groups.items())
 offset=0
 # Najpierw adresy jeszcze niesprawdzane, potem wygasłe wpisy.
 ordered.sort(key=lambda item:(json.dumps(item[0],ensure_ascii=False) in cache, json.dumps(item[0],ensure_ascii=False)))
 for key,sites in ordered[offset:]+ordered[:offset]:
  if all(s.get('coordinates') for s in sites):continue
  t,c,a=key
  if not re.fullmatch(r'26\d{5}',t) or not c or not geo_split(a):counts['niepełny adres']+=1;continue
  ck=json.dumps(key,ensure_ascii=False); rec=cache.get(ck); p=None
  if isinstance(rec,dict) and rec.get('source')==GEO_UUG and geo_valid(rec.get('point')):
   try:
    age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(rec['checked'])).days
    if 0<=age<180:p=rec['point'];counts['cache']+=1
   except (ValueError,TypeError,KeyError):pass
  # Ujemne dopasowanie ma krótki TTL, by nie blokować kolejnych adresów.
  skip=False
  if isinstance(rec,dict) and rec.get('source')==GEO_UUG and rec.get('status')=='no_match':
   try:
    skip=0<=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(rec['checked'])).days<7
   except (ValueError,TypeError,KeyError):pass
  if skip:counts['odroczone niedopasowania']+=1
  if p is None and not skip and counts['zapytania']<limit and errors<3:
   counts['zapytania']+=1
   try:
    payload,url=fetch(key);p=geo_match(payload,key)
    if p:
     rec={'point':p,'source':GEO_UUG,'url':url,'checked':datetime.datetime.now(datetime.timezone.utc).isoformat()};cache[ck]=rec;counts['potwierdzone']+=1
     if save:geo_save_cache(cache_path,cache)
    else:
     counts['brak jednoznacznego dopasowania']+=1
     cache[ck]={'status':'no_match','source':GEO_UUG,'checked':datetime.datetime.now(datetime.timezone.utc).isoformat()}
     if save:geo_save_cache(cache_path,cache)
   except (OSError,ValueError,KeyError) as exc:
    errors+=1;counts['błędy']+=1;print('UUG BŁĄD',key,str(exc),flush=True)
   time.sleep(1)
  if p:
   for s in sites:
    if s.get('coordinates') is None and s.get('coordinate_status')!='konflikt':
     s['coordinates']=p;s['coordinate_status']='GUGiK: punkt budynku (lokal niezweryfikowany)' if key==('2609011','SANDOMIERZ','MICKIEWICZA 43/06') else 'GUGiK: zgodny adres i TERYT';s['coordinate_evidence']=rec
  elif counts['zapytania']>=limit or errors>=3:counts['pozostałe do sprawdzenia']+=1
 if save:geo_save_cache(cache_path,cache)
 features=[{'type':'Feature','geometry':{'type':'Point','coordinates':s['coordinates']},'properties':{'id':s['id'],'place':s['place'],'type_hint':s['type_hint'],'source':GEO_UUG if s.get('coordinate_evidence') else s['source'],'coordinate_status':s['coordinate_status']}} for s in registry['sites'] if geo_valid(s.get('coordinates'))]
 registry['summary']['mapped']=len(features);registry['summary']['geo52']={'normalized_addresses':len(groups),**dict(counts)}
 print('ATLAS PODSUMOWANIE',json.dumps(registry['summary'],ensure_ascii=False),flush=True)
 return {'type':'FeatureCollection','features':features}

ATLAS_HTML='<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Świętokrzyski Atlas Zdrowia | HealthData AI</title><link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css"><link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css"><style>\n*{box-sizing:border-box}body{margin:0;background:#f1f5f8;color:#173247;font:15px system-ui,sans-serif}header{background:#123448;color:white;padding:25px max(20px,calc((100% - 1320px)/2));}header a{color:#b4e7e2}h1{font-size:clamp(24px,4vw,36px);margin:14px 0 4px}p{line-height:1.55}main{max-width:1360px;margin:auto;padding:20px;min-width:0}.panel,article{background:white;border:1px solid #d6e1e9;border-radius:14px;padding:16px;min-width:0;overflow-wrap:anywhere}.stats,.filters,.results{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr))}.stats{margin:16px 0}.stats strong{font-size:27px;display:block;color:#087e82}.filters{margin:12px 0}label{display:grid;gap:5px;min-width:0;font-weight:600}input,select,button{font:inherit;border:1px solid #b8cad5;border-radius:8px;padding:10px;background:white;color:#173247;width:100%;min-width:0}button{width:auto;cursor:pointer}button:disabled{opacity:.45;cursor:default}#map{height:clamp(340px,55vh,620px);border-radius:12px;background:#dce5ec;z-index:0}.legend,.pager{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:14px 0}.dot{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px}.muted,small{color:#536b7d}article h3{margin:0 0 8px;font-size:17px}article p{margin:6px 0}details{margin-top:12px}summary{cursor:pointer;color:#087e82;font-weight:600}.service{border-top:1px solid #d6e1e9;margin-top:12px;padding-top:10px}.results{grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}.marker{border:2px solid white;border-radius:50%;box-shadow:0 1px 5px #526879;display:grid;place-items:center;color:white;font-weight:bold}.leaflet-popup-content{max-width:min(300px,65vw);overflow-wrap:anywhere}#status{margin:12px 0;font-weight:600}a{color:#086d78}button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #168d84} @media(max-width:600px){main{padding:10px}header{padding:18px}.filters{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}}\n</style></head><body><header><a href="index.html">← Statystyki HealthData AI</a><h1>Świętokrzyski Atlas Zdrowia</h1><p>Premium Atlas 5.2.1 · miejsca leczenia, świadczenia i dostępność społeczna</p></header><main><p class="muted">Rejestr NFZ ITL nie obejmuje wszystkich placówek ani wszystkich świadczeń POZ. Rodzaje miejsc ustalono wstępnie według nazw. Terminy i dostępność potwierdź w placówce.</p><div class="stats" id="stats"></div><section class="panel"><div class="filters"><label>Szukaj<input id="search" placeholder="Nazwa, adres, świadczenie"></label><label>Powiat<select id="county"><option value="">Wszystkie</option></select></label><label>Rodzaj miejsca<select id="kind"><option value="">Wszystkie</option></select></label><label>Świadczenie<select id="benefit"><option value="">Wszystkie</option></select></label><label>Kategoria<select id="category"><option value="">Obie</option><option value="1">Stabilny</option><option value="2">Pilny</option></select></label><label>Dostępność (NFZ)<select id="access"><option value="">Dowolna</option><option value="ramp">Podjazd</option><option value="elevator">Winda</option><option value="toilet">Toaleta</option><option value="wheelchairs">Wózki</option><option value="car-park">Parking</option><option value="benefits-for-children">Leczenie dzieci</option></select></label></div><button id="reset">Wyczyść filtry</button><button id="fit">Pokaż wszystkie punkty wyników</button><div id="status" role="status">Wczytywanie danych…</div><div class="legend" id="legend"></div><div id="map" aria-label="Mapa miejsc leczenia"></div><p class="muted">Punkty adresowe GUGiK oraz współrzędne NFZ (niezweryfikowane). Brak punktu nie oznacza braku placówki. Znacznik może obejmować kilka komórek.</p></section><h2>Wyniki wyszukiwania</h2><div id="list" class="results"></div><div class="pager"><button id="prev">Poprzednia</button><span id="page"></span><button id="next">Następna</button></div><p class="muted">Źródła: <a href="https://terminyleczenia.nfz.gov.pl/">NFZ Terminy Leczenia</a> · <a href="https://services.gugik.gov.pl/uug/">GUGiK UUG</a> · OpenStreetMap.</p></main><script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script><script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script><script>\n\'use strict\';const $=id=>document.getElementById(id), E=(tag,t=\'\')=>{let e=document.createElement(tag);e.textContent=t;return e}, norm=x=>String(x??\'\').toLocaleLowerCase(\'pl\').normalize(\'NFD\').replace(/[\\u0300-\\u036f]/g,\'\').replace(/ł/g,\'l\').replace(/\\s+/g,\' \').trim(), val=x=>x==null||x===\'\'?\'brak danych\':String(x), fmt=x=>{if(!x)return \'brak danych\';let d=new Date(x);return Number.isNaN(+d)?String(x):new Intl.DateTimeFormat(\'pl-PL\',{dateStyle:\'medium\',...(String(x).includes(\'T\')?{timeStyle:\'short\',timeZone:\'Europe/Warsaw\'}:{timeZone:\'UTC\'})}).format(d)}, yes=x=>x===\'Y\'?\'tak\':x===\'N\'?\'nie\':\'brak danych\';const colors={\'Oddziały i kliniki\':\'#b73543\',\'Poradnie i przychodnie\':\'#087e82\',\'Diagnostyka\':\'#7749ae\',\'Rehabilitacja\':\'#b45b18\',\'Pozostałe\':\'#586c83\',\'Różne rodzaje\':\'#34465b\'};let reg, map, layer, visible=[],pg=0,by=new Map(), points=[];const size=24, ids=[\'search\',\'county\',\'kind\',\'benefit\',\'category\',\'access\'];function kind(s){let n=norm(s.place);if(/rehabilit|fizjoterap/.test(n))return \'Rehabilitacja\';if(/diagnost|rezonans|tomograf|pracownia/.test(n))return \'Diagnostyka\';if(s.type_hint===\'oddział/klinika\')return \'Oddziały i kliniki\';if(s.type_hint===\'poradnia/przychodnia\'||/gabinet/.test(n))return \'Poradnie i przychodnie\';return \'Pozostałe\'}function opt(id,v){let e=E(\'option\',v);e.value=v;$(id).append(e)}function stat(n,v){let e=E(\'div\');e.className=\'panel\';e.append(E(\'strong\',v.toLocaleString(\'pl-PL\')),E(\'span\',n));$(\'stats\').append(e)}function card(g){let s=g.s,a=E(\'article\'),h=E(\'h3\',val(s.place));a.append(h,E(\'p\',val(s.provider)),E(\'p\',`${val(s.address)}, ${val(s.locality)} · ${val(s.county)}`));let sm=E(\'small\',`${kind(s)} · ${g.ids.length} grup źródłowych · ${g.q.length} rekordów · ${val(s.coordinate_status)}`);a.append(sm);let d=E(\'details\');d.append(E(\'summary\',\'Świadczenia, terminy i dostępność\'));for(let q of g.q){let b=E(\'div\');b.className=\'service\';let st=q.statistics?.[\'provider-data\'],dt=q.dates;b.append(E(\'strong\',val(q.benefit)),E(\'p\',q.case===1?\'Przypadek stabilny\':\'Przypadek pilny\'),E(\'p\',\'Termin NFZ: \'+(dt?.applicable===false?\'nie dotyczy\':dt?.date?fmt(dt.date):val(dt?.pcus))+\' · stan na \'+fmt(dt?.[\'date-situation-as-at\'])),E(\'p\',\'Średni okres: \'+val(st?.[\'average-period\'])+\' dni · oczekujący: \'+val(st?.awaiting)+\' · okres statystyki: \'+val(st?.update)),E(\'p\',\'Rejestracja: \'+val(q.registration_phone)),E(\'p\',\'Podjazd: \'+yes(q.accessibility?.ramp)+\' · winda: \'+yes(q.accessibility?.elevator)+\' · toaleta: \'+yes(q.accessibility?.toilet)+\' · wózki: \'+yes(q.accessibility?.wheelchairs)+\' · parking: \'+yes(q.accessibility?.[\'car-park\'])+\' · dzieci: \'+yes(q.accessibility?.[\'benefits-for-children\'])),E(\'p\',\'Komunikacja: \'+val(q.accessibility?.[\'public-transport-lines\'])));d.append(b)}a.append(d);if(s.coordinates){let l=E(\'a\',\'Wyznacz trasę (OpenStreetMap)\');l.href=\'https://www.openstreetmap.org/?mlat=\'+encodeURIComponent(s.coordinates[1])+\'&mlon=\'+encodeURIComponent(s.coordinates[0])+\'#map=17/\'+s.coordinates[1]+\'/\'+s.coordinates[0];l.textContent=\'Otwórz lokalizację w OpenStreetMap\';l.target=\'_blank\';l.rel=\'noopener\';a.append(l)}return a}\nfunction render(){let total=Math.ceil(visible.length/size);pg=Math.max(0,Math.min(pg,total-1));$(\'list\').replaceChildren(...visible.slice(pg*size,(pg+1)*size).map(card));if(!total)$(\'list\').append(E(\'p\',\'Brak wyników dla wybranych filtrów.\'));$(\'page\').textContent=total?`Strona ${pg+1} z ${total} · ${visible.length} kart`:\'0 wyników\';$(\'prev\').disabled=pg===0;$(\'next\').disabled=pg+1>=total}function fit(){if(map&&points.length)map.fitBounds(points,{padding:[25,25],maxZoom:13})}\nfunction refresh(){pg=0;let groups=new Map(),n=0,m=0;for(let s of reg.sites){if($(\'county\').value&&s.county!==$(\'county\').value||$(\'kind\').value&&kind(s)!==$(\'kind\').value)continue;let qs=(by.get(s.id)||[]).filter(q=>(!$(\'benefit\').value||q.benefit===$(\'benefit\').value)&&(!$(\'category\').value||String(q.case)===$(\'category\').value)&&(!$(\'access\').value||q.accessibility?.[$(\'access\').value]===\'Y\')&&norm([s.place,s.provider,s.address,s.locality,q.benefit].join(\' \')).includes(norm($(\'search\').value)));if(!qs.length)continue;n++;if(Array.isArray(s.coordinates))m++;let key=JSON.stringify([s.provider_code,s.registry_number,s.resort_VII,s.provider,s.place,s.teryt,s.address,s.locality,s.coordinates]);if(!s.provider_code||!s.address||!s.place)key=s.id;let g=groups.get(key);if(!g){g={s,q:[],ids:[]};groups.set(key,g)}g.ids.push(s.id);g.q.push(...qs)}visible=[...groups.values()].sort((a,b)=>String(a.s.locality).localeCompare(String(b.s.locality),\'pl\')||String(a.s.place).localeCompare(String(b.s.place),\'pl\'));$(\'status\').textContent=`${n} grup źródłowych · ${m} ze współrzędnymi · ${visible.length} kart · stan danych: ${fmt(reg.fetched)}`;points=[];if(layer){layer.clearLayers();let pos=new Map();for(let g of visible){let p=g.s.coordinates;if(!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite))continue;let k=p.join(\',\');if(!pos.has(k))pos.set(k,[]);pos.get(k).push(g)}for(let gs of pos.values()){let [lon,lat]=gs[0].s.coordinates,types=new Set(gs.map(g=>kind(g.s))),c=colors[types.size===1?[...types][0]:\'Różne rodzaje\'];points.push([lat,lon]);let popup=E(\'div\');popup.append(E(\'strong\',`${gs.length} kart pod tym punktem`));for(let g of gs)popup.append(card(g));let icon=L.divIcon({className:\'\',html:`<div class="marker" style="background:${c};width:30px;height:30px">${gs.length}</div>`,iconSize:[30,30],iconAnchor:[15,15]});L.marker([lat,lon],{icon}).bindPopup(popup,{maxWidth:320,maxHeight:300}).addTo(layer)}}render()}\n$(\'prev\').onclick=()=>{pg--;render()};$(\'next\').onclick=()=>{pg++;render()};$(\'fit\').onclick=fit;$(\'reset\').onclick=()=>{ids.forEach(id=>$(id).value=\'\');if(reg){refresh();fit()}};fetch(\'medical-registry.json\').then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(r=>{reg=r;for(let q of r.queues){if(!by.has(q.site_id))by.set(q.site_id,[]);by.get(q.site_id).push(q)}stat(\'Grupy miejsc\',r.sites.length);stat(\'Rekordy świadczeń\',r.queues.length);stat(\'Ze współrzędnymi\',r.sites.filter(s=>Array.isArray(s.coordinates)).length);stat(\'Powiaty\',new Set(r.sites.map(s=>s.county).filter(Boolean)).size);for(let v of [...new Set(r.sites.map(s=>s.county))].filter(Boolean).sort())opt(\'county\',v);for(let v of [...new Set(r.queues.map(q=>q.benefit))].filter(Boolean).sort())opt(\'benefit\',v);for(let [n,c] of Object.entries(colors)){if(n!==\'Różne rodzaje\')opt(\'kind\',n);let e=E(\'span\'),dot=E(\'span\');dot.className=\'dot\';dot.style.background=c;e.append(dot,E(\'span\',n));$(\'legend\').append(e)}if(window.L){map=L.map(\'map\').setView([50.75,20.75],8);L.tileLayer(\'https://tile.openstreetmap.org/{z}/{x}/{y}.png\',{maxZoom:19,attribution:\'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors\'}).addTo(map);layer=(L.markerClusterGroup?L.markerClusterGroup({maxClusterRadius:45}):L.layerGroup()).addTo(map)}else $(\'map\').textContent=\'Mapa niedostępna. Lista działa niezależnie.\';ids.forEach(id=>$(id).addEventListener(\'input\',refresh));refresh();fit()}).catch(e=>$(\'status\').textContent=\'Nie udało się wczytać rejestru: \'+e.message);\n</script></body></html>\n'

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
 for code in WHO_SERIES: run("WHO:"+code,lambda code=code:who_rows(code,now))
 if not all(any(r['code']=='WHO:'+code for r in rows) for code in WHO_SERIES): raise RuntimeError('Niepełny pilot WHO; sprawdź logi')
 # 5.0.1: ochrona wszystkich 2520 kluczy WHO potwierdzonych w teście lokalnym.
 actual_who={(r['code'],r['country'],r['year']) for r in rows if r['source']=='WHO — GHO'}
 expected_who={('WHO:'+c,n,y) for c in WHO_SERIES for n in COUNTRIES.values() for y in range(2000,2024)}
 if not expected_who.issubset(actual_who): raise RuntimeError('Utrata pokrycia WHO 4.2.2')
 check_baseline_412(rows)
 regional=regional_rows(now)
 rows.extend(regional)
 logs.append(dict(code='GUS:REGIONAL:5.0.1',status='OK',count=len(regional),message='14 powiatów i region NUTS 2'))
 check_baseline_412(rows)
 check_baseline_501(rows)
 registry,geo=mr_import(now)
 geo=geo_enrich(registry,limit=int(os.environ.get("HEALTHDATA_GEO_LIMIT","60")))
 rows.sort(key=lambda r:(r['code'],r['country'],r['year']))
 reports=[]
 for code in sorted({r['code'] for r in rows if r['source'] not in ('NFZ','WHO — GHO')}):
  group=[r for r in rows if r['code']==code]
  for year in sorted({r['year'] for r in group},reverse=True):
   a=sorted((r for r in group if r['year']==year),key=lambda r:r['value']); lo,hi=a[0],a[-1]
   reports.append(dict(code=code,name=hi['name'],year=year,count=len(a),minimum=lo,maximum=hi,median=statistics.median(r['value'] for r in a),generated=now))
 (OUT/'data.json').write_text(json.dumps(dict(fetched=now,rows=rows,logs=logs,reports=reports),ensure_ascii=False),encoding='utf-8')
 with (OUT/'data.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 (OUT/'medical-registry.json').write_text(json.dumps(registry,ensure_ascii=False),encoding='utf-8')
 (OUT/'medical-map.geojson').write_text(json.dumps(geo,ensure_ascii=False),encoding='utf-8')
 (OUT/'atlas.html').write_text(ATLAS_HTML,encoding='utf-8')
 index=OUT/'index.html'
 if index.exists():
  h=index.read_text(encoding='utf-8'); link='<div id="atlas52-link" style="padding:12px;background:#087f81;text-align:center"><a style="color:white;font-weight:bold" href="atlas.html">Świętokrzyski Atlas Zdrowia — otwórz mapę</a></div>'
  if 'id="atlas52-link"' not in h:h=re.sub(r'(<body[^>]*>)',lambda m:m.group(1)+link,h,count=1,flags=re.I);index.write_text(h,encoding='utf-8')
 print('Pobrano',len(rows),'obserwacji')
if __name__=='__main__': main()
