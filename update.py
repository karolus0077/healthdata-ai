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
BASELINE_411 = (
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
 'twTAOAWMCBgJMDJglOlGf9vtGECdClCn43tudXH2P749+9ad/Pyff/fr//GrX8rp/tT0/63v0vs/pPfS07ZLX8+a7ruy9eXuXNn6'
 'ar+cydt9cfNrfnVx48vem1fafXHry359cevL3pn02HNd84t9uq71db6aldd3ZfNrfbmy8dW+mjXWdWHra325sPGlfjGjqfPS1pe7'
 'e2njC96bY9N9ceuLfn1x68t+Pe+j89Lml7xzaeMLfj0loe/K1pe7c2Xjq907Td59cetrfn1x68te99fyl6dJu69tfM1fnkrsvbb1'
 'Nb+6tvE1vzrN1XVh66t9ubD1pe6deem/uvlFv7668ZW/OiPQdWHr6325sPGlvt5h3Xdla+brHaZ9V7b+G7RzZfOr/XIPXv/V7a/6'
 '1dWNr/yLfUqdl7a+5t1LG1/wF/s6Oi9tfcG7l7a+4C9/++6+uPlFv7q452UvO0tj7xev/osbX/brX1H6rmx9wTtXtr7a13eeOy9t'
 'fr07lza+4Nf36/qubH25O1eOf7X+pPvm05eXNrzevUsbX3DXzacvrmx9uV03nx6u7Lz5tH9x82vuvPm0vbj35tP+xa0vu/fm08PF'
 '7TefXl3X/GLbbz49XNdz8+mLK5tfa8/Np+2VPTefXl/Y+lp7bj5tL+y7+fTlpa0vt+/m0/bS3ptP+xe3vujem08PF3fdfPry0uaX'
 '3HXzaXtp182nL65sfbldN5+2V/befNq/uPU19958erh43V/LnTef9q9tfM2dN5/2rm19zZ03n7bX9tx8en1h66vtufn0cGHvzacD'
 'Vze/6N6bT9ure24+vb6w9fX23HzaXth18+mLK1szu24+fXFl679BXTefHq/svPl04Or2V91582l7dd/Npy8vbX3NfTeftpf23Xz6'
 '8tLWF9x38+nh0s6bT/sXN7/ozptPLxcvO0uj9+bTgYsbX3bXzacvrmx9wV03nx6u7Lr59OWlza+36+bT9tKum09fXNn6cg/dfPrV'
 'n/54/wn4T3/8eRJ/cvrz326fz/X1b//969v/+u3nv/7xN7/+5c/+24k/kZPH//ffnzbara/Wbz5OMSJgJMDIgFGmG/cb7SYbDjAE'
 'MDxgBMA4Xqe/+dO//eLPf/zN11/9/uvfff2HRyfc/aOx3sc5EXIS5GTIKYwzogfGOQ5yBHI85ATIOV7Pv/3TP//yt4+Xx7t/NLZD'
 '9fI47fI07fI87fIy6fIRFV693E27XKZd7qddHqZdPqrq/vR4tZzkjpodvDpOujpNujpPurpMuXpcuQ5e7SZdLZOu9pOuDpOuPl5r'
 'v/vFX77+869/+S8PQHLNnzeOAHEqkKYCeSpQJgIjavcI4KYCMhXwU4EwFRhTibf/+fXvv35atp2T9lquC3GykCYLebJQpgqjCrou'
 'uMmCTBb8ZCFMFo7X5M7V3jV//K1dHSddnSZdnSddXaZcPaJ6a1e7SVfLpKv9pKvDpKuP19rvv/7X3/ziD7//xeMKHl3zB99jQpws'
 'pMlCniyUqcKICj4muMmCTBb8ZCFMFkbV5G9/8fRN8Hn1binp4cvjtMvTtMvztMvLpMvH1fDw5W7a5TLtcj/t8jDt8jFVt3PPTaS9'
 'aCuXx2mXp2mX52mXl0mXjyrayuVu2uUy7XI/7fIw7fLjVffnX/zhd7++/b/u7xnffRf804vU/DlirBQxKWFSxqRCSSPKfqzkMEkw'
 'yWNSwKQRNf7rX/72Nzsf2O/+L81tcoyI04k0ncjTiTKZGNMDxwg3nZDphJ9OhOnE8er8yy/+5f/4+l///ddf776tiG/+MDPOiZCT'
 'ICdDTmGcEeU/znGQI5DjISdAzvF6vv3Pn/6ff/3Lw+WnrnnRr14ep12epl2ep11eJl0+osKrl7tpl8u0y/20y8O0y0dU3c7mKCfN'
 'PzJWL4/TLk/TLs/TLi+TLh9TtLXL3bTLZdrlftrlYdrlY6ruz7/+/P/+x9e/+cNf/s9H5VRie+0eVyKiJETJiFIIZVR5H1ccogii'
 'eEQJiFKv3Yc5KB9Wi/c/W1ws314tLs836w9Xb1cP+/jcST5xI9ugiYoclTgqc1TBqCP90UQ5jhKO8hwVOGp8tV9/c331/smJ9xOK'
 'S1fX1J0IOQlyMuQUxmlok7rjIEcgx0NOgJzR9fxmsXm/vrr5ePbQX5LdaezpiyNOhJwEORlyCuOM74sjjoMcgRwPOQFyxtfz8vbT'
 '2beL5w67+6btXOrqjGNSxKSESRmTCiU19MgxyWGSYJLHpIBJ42t8tbh4fCc6ie6k65NVxYiAkQAjA0aZbjR0wrDhAEMAwwNGAIyW'
 'Or39tH6zuVk+SMkFkdRZ8XUpYlLCpIxJhZKa+qEuOUwSTPKYFDCpsca/WWzOb7aSeHHR93dLRYqYlDApY1KhpNZuqUgOkwSTPCYF'
 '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'
 '+0y9fqxkuhkyZYZMP0OmWn/u3/5LdlHZLqqYRen13n6Us4sSuyhvF6XZV6/vTyezpGyWVKySVHvqdZIzSxKzJG+WpNZPh342SZZh'
 '2TKsGIbp9dahMGcZJpZh3jJMsc8O/MKXTNOyaVqxTNPstQNpzjRNTNO8aZpav+39Lp3MkrJZUrFK0uuvvSRnliRmSd4sSa2fDu6W'
 'SKZp2TStWKbp9dfBNGeaJqZp3jRNs9++2OKT7KKyXVQxi1LtsS+inF2U2EV5uyjFvvpyC1qyi8p2UcUsSrOvvoxydlFiF+XtotT6'
 'qrovMs2SmmdJLXOk6vVgNdXNkiqzpPpZUvX69eAG4GQbl23jimmcYk8ejHO2cWIb523j1Pqusmc9zZCZZ8gs9pl6vVjJdDNkygyZ'
 'foZMtf7cP5KR7KKyXVQxi9Lrvf0oZxcldlHeLkqvr/aODCW7qGwXVcyiFPtqL8rZRYldlLeLUuyrgbNsyTwxmycW60TNnhtIdOaJ'
 'Yp7ozRNH9+PYKaapdX5Ng50V7aJn3zeLmu0UbVG0vaIdUHvkcU/jxGyeWKwT4b4ZeezTOFHME715omI/1o9/zpCaZ0ktc6Rq9mf9'
 'GOgMqTJLqp8lVbFfDx4HtQvLlmHFMEyzFw8eC7ULE8swbxmm22d7x0PNsrJhVrHLUu6xvWOiZllimOUNsxT7a+C4qGVcto0rpnGa'
 'vTZwbNQyTmzjvG2cat8dPj5qmpeN84ptnm7vHT5GaponxnneOE+x/w4dJzXLyoZZxS5Ls98OHSs1yxLDLG+YpdhfQ8dLTfOycV6x'
 'zdPst6FjpqZ5YpznjfN0+2//uKldWLYMK4Zhyj23f+zULkwsw7xlmGqfHTh+aheWLcOKYZhunx04hmoXJpZh3jJMsc+OHUedJTfP'
 'lFvmydXsyWPHUmfJlZly/Uy5mv07dDzVNjBbBxbjQNUeHTqmahso1oHeOlCxD+vHVWdIzbOkljlSNXuzfmx1hlSZJdXPkqrYrweP'
 'r9qFZcuwYhim2YsHj7HahYllmLcM0+yzQ8dZ7cKyZVgxDFPts0PHWu3CxDLMW4ap9tnw8db/v7g7trYbB4IgmpKm+xtgMMo/jT1r'
 '6Mgg+B4FTDUSqGtg6GGIuDkOmFfeZL/B5zXXuKkDpg+Ye9/nnydUb/uub59K/ZYafamrLfX/R9CVqr6U+lLuS/3spF7umbLAoIEL'
 'Bvbm9eWOKAuIBkwDfd/B5/1OHhkJ5Aogjd/F591MHlECcQLp+06me5VYe4Dti2s3fgPTnUisLbBtsN0637d9Rio9uPSFpXtn+7aL'
 'SKXFpc2l++b6YY8QrA+0fpH1xhl/2AEE60LrRuud8z7f3yPzg81faL515ue7d2RebN5svm/uZ3tzVHpw6QtLN875bOeNSotLm0v3'
 'zfXTvhqZH2z+QvONc/60a0bmxebN5lvn/r4nhrUH2L64du+s33e8sLbAtsF253xP9rOw9gDbF9dune/JbhXWFtg22O6b7297UQlm'
 'ZJgrwjR+C992mhKMMowzTON387SPhPYH3L/Yfue38bRLhPYF9w33++b/8x4Qj4wEcgWQxm/i8w4PjyiBOIH0fSfT/RusPcD2xbUb'
 'v4Hp7gzWFtg22G6c79neC9YeYPvi2p3zPdtZwdoC2wbbnfP9vG9CE4MnLpxonf3nXRGaEE+YJ159F/Xrl1+9rHbbj/j2gtpiubCy'
 'sLKx8k9j+eUeQdSrsKew57CHzcvnO/Zxsw6YOmD6gInN0PRqeoqqHKUc5RxFjsXtUndIqpikmOSYhE3Ewy3oHFZJTEnMSQwckPmd'
 '4aBWUU1RzVENm5LZbduQVDFJMckxCZuIp7upQa2imqKaoxo5JfcrnSmqcpRylHMUOBaTm5ApqnKUcpRzFDYW3+4HHlDriKojqo+o'
 '3DQ9XaVLcpXllOWc5bBR+XzNLG7WAVMHTB8wsRma3s5KUZWjlKOco7ixmF1qSlGVo5SjnKPAsXi+9hMWKy4qLjouvp6c55/S3u4J'
 '/cPPZ/+tXWBbYNtg+6e1/fLGUFisuKi46LgITs7nu0MH1Dqi6ojqIyo4TdNbRDmskpiSmJMYOyC3+0Qxq4KWgpaDFjgbDzeLklxl'
 'OWU5Zzl0VOZ3jKJehT2FPYc9cF5mt41iVgUtBS0HLXA2nu4dRb0Kewp7DnvsvNxvIOWwSmJKYk5i6IBM7iLlsEpiSmJOYuCAfLuV'
 'dMStQ64OuT7kknP1dD8pC1YaVBp0GgSHpu2V+y61jqg6ovqICk7T7vPsm1glMSUxJzFyQDbfFd/EKokpiTmJoQPS8vZ1j1kHTB0w'
 'fcDcm6GNp6Hfpaovpb6U+1I/O6m2d493gKIB0YBpoO+Qdx/y3UUqgSiBOIH0Hfzio7WL7QLbAtsG261nufBG61q6uLS4tLl03zEu'
 'v0S6XC+0LrRutN55qquPba7ni82LzZvN9x3t2tuSa+ni0uLS5tJ9x7j+fOJ6vti82LzZfOvRrjwVuNgusC2wbbDdeZZLz+Ittgts'
 'C2wbbPed5f4Lb/tMZRhlGGeYxhFYf8Fso19wX3DfcL/vfHef5NpFKoEogTiB9B384vNTi+0C2wLbBtuNZ7n21NJiu8C2wLbBdudZ'
 '7rwgtEcUT4gnzBN/j/v3f1sDczo='
)

def check_baseline_411(rows):
 import base64,zlib
 expected={tuple(k) for k in json.loads(zlib.decompress(base64.b64decode(BASELINE_411)))}
 actual={(r['source'],r['code'],r['country'],r['year'],r['unit']) for r in rows}
 if len(actual)!=len(rows): raise RuntimeError('Duplikaty kluczy danych')
 missing=expected-actual
 if missing: raise RuntimeError(f'Utrata pokrycia 4.1.1: {len(missing)} kluczy; przykłady: {sorted(missing)[:10]}')
 print('Pokrycie 4.1.1 zachowane:',len(expected),flush=True)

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
 check_baseline_411(rows)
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
