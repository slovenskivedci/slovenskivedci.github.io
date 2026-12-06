import oyaml as yaml
import os
import re
import math

import glob
countries={}
institutions={}
alllst=[]

stats={
    "countries" : {},
    'man':0,
    'woman':0,
    'hindex':[],
    'affiliation': {},
    'fields': {}
      }


#os.system("rm country_*")
#os.system("rm affiliation_*")
# Keep _data/city_coords.yaml (Nominatim cache). Only rebuild generated files.
for _gen in ("all.yaml", "page.yaml"):
	_gp = os.path.join("_data", _gen)
	if os.path.exists(_gp):
		os.remove(_gp)


import unicodedata

def repl(text):
	return unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode('UTF-8').replace(",","_").replace("(","_").replace(")","_")

def _js_str(s):
	return "'"+str(s).replace("\\","\\\\").replace("'","\\'")+"'"

def _js_num(v):
	if isinstance(v, float):
		return ("%.1f" % v)
	return str(v)

# Superfields for the stats chart only. Profile "field" values stay narrow.
# First match wins. More specific keywords first.
FIELD_GROUPS = [
	('umelá inteligencia', [
		'umela inteligencia', 'odporucacie system', 'optimalizac', 'strojove ucenie', 'pocitacove videnie',
		'robotika', 'strojove videnie',
	]),
	('matematika', [
		'funkcionalna analy', 'diferencialna geometr', 'diferencialna geom',
		'teoria grafov', 'diferencialne rovnice', 'numericka matemat',
		'aplikovana matemat', 'teoria pravdepodobnosti', 'matemat',
	]),
	('informatika', [
		'kvantova informac', 'distribuovane', 'bioinformatik',
		'aplikovana informatik', 'informatik', 'datova veda',
		'programovacie jazyky', 'web system', 'pocitacova grafik',
		'grafove algoritm', 'geograficke informacne', 'geovizualiz',
		'komplexne a adaptivne', 'komplexne system',
	]),
	('biológia', [
		'fyziologia rastlin', 'fyziologia zivocich', 'fyziologia buniek',
		'neurobiologia rastlin', 'genetika drevin', 'genetika a molekular',
		'genetika rastlin',  # plant genetics is biology, not medical 'genetik'
	]),
	('fyzika', ['termodynam', 'fyzika polymer']),
	('medicína', [
		'muskuloskeletal', 'mri', 'mr zobraz', 'metabolicke mr',
		'mikrobiol', 'lekarska biol', 'genetika rakoviny',
		'kardiovaskularna genetik', 'molekularna biomedicin',
		'lekarska fyz', 'lekarska biochem', 'lakarska chem',
		'behavioralna medic', 'verejne zdravot', 'interna medic',
		'medicinske zobraz', 'vyvoj lieciv', 'reprodukcne zdrav',
		'neuroimun', 'neurogenetik', 'neuroved', 'neurol',
		'kardio', 'onko', 'imunol', 'virol', 'farmak', 'epidemiol',
		'patofyziol', 'patol', 'hematol', 'radiol',
		'oftalm', 'pediatr', 'reumat', 'biomedicin',
		'tkanivov',
		'toxikol', 'hygien', 'fyziologia', 'imun', 'genetik',
		'androlog',
		'probiot',  # probiotic clinical trials; must beat 'vyziva' (biológia)
	]),
	('biológia', [
		'ochrana les', 'genomik', 'genomov', 'pre-mrna', 'splicing',
		'fyziologia rastlin', 'fyziologia zivocich', 'fyziologia buniek',
		'neurobiologia rastlin', 'biotechnolog', 'biosenzor',
		'rastlinna', 'biologia rastlin', 'botanik', 'entomol', 'parazitol',
		'paleobiol', 'fytolog', 'biogeograf', 'fylogenom',
		'vegetacna', 'behavioralna ekolog', 'ekolog',
		'vyziva zvierat', 'vyziva', 'krmiv', 'mikroelement',
		'biologia ryb', 'reprodukcna biol', 'reproduktivna',
		'biologia reprodukcie', 'synteza protein', 'genova expres',
		'genetika drevin', 'molekularna a bunkova', 'molekularna biol',
		'genetika a molekular', 'lesnictvo', 'chemia dreva',
		'biologia',
	]),
	('geovedy', [
		'geofyz', 'geochem', 'strukturalna geol', 'geol', 'hydrol',
		'geochronol', 'seizmol', 'vulkanol', 'oceanograf', 'klimatick',
		'geograf', 'geomorf', 'geoekol', 'paleontol',
	]),
	('inžinierstvo', [
		'chemicke inzinier', 'elektrotechnik', 'elektronik',
		'energetik', 'environmentalne inzinier', 'vyrobne technolog',
		'kolajove vozidl', 'aplikovana mechanik', 'telekomunik',
		'potravinarska technolog', 'organicka technolog',
		'automatizac', 'kybernet', 'bezdrotove siete',
		'dopravnik',  # conveyor engineering; must beat 'logistik' (ekonómia)
	]),
	('fyzika', ['fyzika polymer', 'termodynam']),
	('chémia', [
		'enzymol',
		'biochem', 'fyzikalna chem', 'anorgan', 'organick',
		'analyticka chem', 'makromolekular', 'teoreticka chem',
		'environmentalna chem', 'farmaceuticka chem', 'materialova chem',
		'medicinalna chem', 'polymer', 'vypoctova chem', 'vypoctova katalyz',
		'mechanochem', 'krystalograf', 'ilove mineral', 'biopolymer',
		'membran', 'bunicin', 'lignoceluloz', 'celuloz', 'chemick', 'chem',
	]),
	# Wood physics is materials science, not biology/physics bucket.
	('materiály', [
		'fyzika dreva',
	]),
	('fyzika', [
		'rontgenov', 'rontgenovy rozptyl',
		'fyzika polymer', 'termodynam', 'subjadr', 'tuhych latok',
		'kondenzovanych', 'fyzika castic', 'fyzika neutr', 'fyzika plazm',
		'elektronova a plazmov', 'fyzika magnet', 'fyzika makkych',
		'fyzika pevnych', 'experimentalna fyz', 'teoreticka fyz',
		'aplikovana fyz', 'matematicka fyz', 'kvantov',
		'astronom', 'nanooptik', 'fotonik', 'optika',
		'fotovolta', 'fotovolt', 'supravodic',
		'magneticka rezonanc', 'nuklearna magneticka',
		'fyzik', 'jadr',
	]),
	('materiály', [
		'nanomaterial', 'nanotechnol', 'antibakterialne material',
		'opticke material', 'materialova veda', 'materialy', 'material',
		'metalurg', 'praskov', 'kompozit',
	]),
	('ekonómia a manažment', [
		'medzinarodna ekon', 'polnohospodarska ekon', 'ekon',
		'financny manazment', 'manazment', 'logistik',
		'risk management', 'rizik', 'podnikov',
	]),
	('spoločenské vedy', [
		'kognitivna psycholog', 'socialna psycholog', 'psycholog',
		'sociolog', 'predskolska pedagog', 'rane detstvo',
		'cudzie jazyky', 'fonetik', 'lingvist',
	]),
]

AREA_LABELS = set(label for label, _keys in FIELD_GROUPS)

def _has_ai_token(norm):
	# whole-token 'ai' only; avoid substring false positives
	padded = ' ' + norm.replace('/', ' ').replace('_', ' ').replace('-', ' ') + ' '
	return ' ai ' in padded

def field_group(field):
	raw = field if field is not None else ""
	if str(raw).strip() == "":
		return 'ostatné'
	norm = repl(str(raw)).lower()
	for label, keys in FIELD_GROUPS:
		for key in keys:
			if key in norm:
				return label
	if _has_ai_token(norm):
		return 'umelá inteligencia'
	return 'ostatné'

for y in glob.glob("./people/*.yaml"):
	print(y)
	with open(y) as f:
		dic = yaml.safe_load(f)

		if int(dic['hindex']) < 30:
			continue

		if dic['country'] not in countries:
			countries[dic['country']] = []

		if dic['affiliation'] not in institutions:
			institutions[dic['affiliation']] = []

		dic["countryurl"]=repl(dic["country"].replace(" ","_"))
		dic["fieldurl"]=repl(dic["field"].replace(" ","_"))
		# Oblasť: optional "areas:" list in the yaml (primary first, max 2) overrides
		# the keyword mapping of "field". Only the primary area counts in statistics,
		# the map and Súvislosti; the secondary one is an extra card tag/filter class.
		_areas = [str(a).strip() for a in (dic.get("areas") or []) if str(a).strip()]
		_bad = [a for a in _areas if a not in AREA_LABELS]
		if _bad or len(_areas) > 2:
			raise SystemExit("Bad 'areas' in %s: %r (allowed: max 2 of %s)" % (y, _areas, sorted(AREA_LABELS)))
		dic["area"] = _areas[0] if _areas else field_group(dic.get("field") or "")
		dic["areaurl"]=repl(dic["area"].replace(" ","_"))
		dic.pop("areas", None)
		if len(_areas) == 2 and _areas[1] != _areas[0]:
			dic["area2"] = _areas[1]
			dic["area2url"] = repl(_areas[1].replace(" ","_"))
		dic["positionurl"]=repl(dic["position"].replace(" ","_"))
		dic["affiliationurl"]=repl(dic["affiliation"].replace(" ","_"))
		dic["cityurl"]=repl(dic["city"].replace(" ","_"))
		dic["sexurl"]=repl(dic["sex"].replace(" ","_"))

		dic["last"]=repl(dic["last"])
		
		links=dic['links']
		def _link_label(k):
			# "web 1" -> "web1" (glue trailing number to the word)
			return re.sub(r'\s+(\d+)$', r'\1', str(k))
		links=[ [_link_label(k), links[k]] for k in links]

		links = sorted(links, key=lambda kv: kv[0].lower())

		dic['links'] = links

		try:
			  if len(dic["sex"] )==3:
				  stats["man"]+=1
			  else:
				  stats["woman"]+=1
		except:
			print("Error in SEX in ",y,"SEX = ",dic["sex"],"LENGTH = ", len(dic["sex"]))


		institutions[dic['affiliation']].append(dic)

		if dic["country"] not in stats["countries"]:
			stats["countries"][dic["country"]] = 0
		if dic["affiliation"] not in stats["affiliation"]:
			stats["affiliation"][dic["affiliation"]] = 0
		stats["countries"][dic["country"]] += 1
		stats["affiliation"][dic["affiliation"]] += 1
		field = dic.get("field") or ""
		group = dic["area"]  # primary area only
		if group not in stats["fields"]:
			stats["fields"][group] = []
		stats["fields"][group].append(int(dic['hindex']))
		if "field_members" not in stats:
			stats["field_members"] = {}
		if group not in stats["field_members"]:
			stats["field_members"][group] = []
		label = str(field).strip() or "neuvedené"
		if label not in stats["field_members"][group]:
			stats["field_members"][group].append(label)
		stats["hindex"].append(int(dic['hindex']))

		countries[dic['country']].append(dic)
		alllst.append(dic)






def _hindex_is_frozen(person):
	v = person.get("hindex_frozen")
	if v is True:
		return True
	if v is False or v is None:
		return False
	return str(v).strip().lower() in ("true", "yes", "1")

def _sk_date_from_iso(s):
	m = re.match(r'^(\d{4})-(\d{2})-(\d{2})$', str(s or "").strip())
	if not m:
		return None
	return "%d. %d. %d" % (int(m.group(3)), int(m.group(2)), int(m.group(1)))

def _hindex_frozen_note(person):
	d = _sk_date_from_iso(person.get("last_update"))
	if not d:
		return "Profil na Google Scholar je momentálne nedostupný, preto h-index zatiaľ neaktualizujeme."
	return "Hodnota zo dňa %s. Profil na Google Scholar je momentálne nedostupný, preto h-index zatiaľ neaktualizujeme." % d

alllst = sorted(alllst,key= lambda e: (-int(e['hindex']), e['last'] ))

for _person in alllst:
	if _hindex_is_frozen(_person):
		_person["hindex_frozen"] = True
		_person["hindex_frozen_note"] = _hindex_frozen_note(_person)
	else:
		_person.pop("hindex_frozen", None)
		_person.pop("hindex_frozen_note", None)
print("hindex_frozen", sum(1 for e in alllst if e.get("hindex_frozen")),
	[(e.get("name"), e.get("hindex"), e.get("last_update")) for e in alllst if e.get("hindex_frozen")])

# Optional witty one-liner; omit empty from all.yaml cleanliness is fine — keep if present.
pribeh_have = sum(1 for e in alllst if str(e.get('pribeh') or '').strip())
pribeh_missing = len(alllst) - pribeh_have
print('pribeh present', pribeh_have, 'missing', pribeh_missing)

with open(r'_data/all.yaml', 'w') as file:
	documents = yaml.dump(alllst, file)


import numpy as np

hindexes = stats['hindex']
max_h = max(hindexes)
# Regular decades; last bin ends at the current max h-index.
# Histogram edges go to the next multiple of 10 after max (269 -> 270).
top_edge = (max_h // 10 + 1) * 10
edges = list(range(30, top_edge + 1, 10))

xcount = "["
for i, lo in enumerate(edges[:-1]):
    hi = max_h if i == len(edges) - 2 else edges[i+1] - 1
    xcount += "'"+str(lo)+"-"+str(hi)+"',"
xcount += "]"
stats["hindex_hist_x"] = xcount

stats["hindex_hist_count"] = [int(e) for e in np.histogram(hindexes, bins=edges)[0]]
stats["hindex_hist_count"] = "["+",".join([str(e) for e in stats["hindex_hist_count"]])+"]"

print(stats["hindex_hist_x"],stats["hindex_hist_count"])


def parse_year(val):
    if val is None or val == '':
        return None
    if isinstance(val, int):
        return val
    try:
        return int(val)
    except (TypeError, ValueError):
        return None

years = []
unknown_years = 0
year_hindex_points = []
for person in alllst:
    y = parse_year(person.get('year'))
    if y is None:
        unknown_years += 1
    else:
        years.append(y)
        card_id = ":".join([
            str(person.get("last") or ""),
            str(person.get("countryurl") or ""),
            str(person.get("affiliationurl") or ""),
            str(person.get("cityurl") or ""),
            str(person.get("positionurl") or ""),
            str(person.get("fieldurl") or ""),
            str(person.get("sexurl") or ""),
        ])
        pname = person.get("name") or person.get("last") or ""
        year_hindex_points.append("{x:%d,y:%d,name:%s,id:%s,field:%s,area:%s}" % (
            y, int(person['hindex']), _js_str(pname), _js_str(card_id),
            _js_str(person.get("field") or ""),
            _js_str(person.get("area") or "")))

if years:
    max_year = max(years)
    min_year = min(years)
    floor_decade = (min_year // 10) * 10
    top_edge = (max_year // 10 + 1) * 10
    year_edges = list(range(floor_decade, top_edge + 1, 10))

    yxcount = "["
    for i, lo in enumerate(year_edges[:-1]):
        hi = max_year if i == len(year_edges) - 2 else year_edges[i+1] - 1
        yxcount += "'"+str(lo)+"-"+str(hi)+"',"
    yxcount += "'neuvedený',"
    yxcount += "]"
    stats["year_hist_x"] = yxcount

    year_counts = [int(e) for e in np.histogram(years, bins=year_edges)[0]]
    year_counts.append(unknown_years)
    stats["year_hist_count"] = "["+",".join([str(e) for e in year_counts])+"]"
else:
    stats["year_hist_x"] = "['neuvedený',]"
    stats["year_hist_count"] = "["+str(unknown_years)+"]"

stats["year_hindex_xy"] = "["+",".join(year_hindex_points)+"]"

print(stats["year_hist_x"], stats["year_hist_count"])
print("scatter", len(year_hindex_points), "unknown", unknown_years, "people", len(alllst))



d = stats["countries"]
d = sorted([(k,d[k]) for k in d],  key = lambda e: (-e[1],repl(e[0])))
countries = "["+ ",".join(["'"+str(e[0]).replace("'","\\'")+"'" for e in d])+"]"
countriesCount ="["+ ",".join([str(e[1]) for e in d])+"]"

stats["country"]=countries
stats["countryCount"]=countriesCount
countryUrl = "["+ ",".join(["'"+repl(str(e[0]).replace(" ","_")).replace("'","\\'")+"'" for e in d])+"]"
stats["countryUrl"]=countryUrl



d = stats["affiliation"]
d = sorted([(k,d[k]) for k in d],  key = lambda e: (-e[1],repl(e[0])))
affiliation = "["+ ",".join(["'"+str(e[0]).replace("'","\\'")+"'" for e in d])+"]"
affiliationCount ="["+ ",".join([str(e[1]) for e in d])+"]"

stats["affiliation"]=affiliation
stats["affiliationCount"]=affiliationCount


d = stats["fields"]
rows = []
for name, hs in d.items():
	n = len(hs)
	mn = min(hs)
	mx = max(hs)
	avg = round(sum(hs) / float(n), 1)
	med = round(float(np.median(hs)), 1)
	rows.append((name, n, mn, avg, mx, med))
rows = sorted(rows, key=lambda e: (-e[1], repl(e[0]).lower()))

odbor = "["+ ",".join([_js_str(e[0]) for e in rows])+"]"
odborCount ="["+ ",".join([str(e[1]) for e in rows])+"]"
odborMin ="["+ ",".join([_js_num(e[2]) for e in rows])+"]"
odborAvg ="["+ ",".join([_js_num(e[3]) for e in rows])+"]"
odborMax ="["+ ",".join([_js_num(e[4]) for e in rows])+"]"
odborMedian ="["+ ",".join([_js_num(e[5]) for e in rows])+"]"

stats["odbor"]=odbor
stats["odborCount"]=odborCount
stats["odborMin"]=odborMin
stats["odborAvg"]=odborAvg
stats["odborMax"]=odborMax
stats["odborMedian"]=odborMedian
odborUrl = "["+ ",".join([_js_str(repl(e[0].replace(" ","_"))) for e in rows])+"]"
stats["odborUrl"]=odborUrl

odbor_key = []
members = stats.get("field_members") or {}
for e in rows:
	names = sorted(members.get(e[0], []), key=lambda s: repl(s).lower())
	odbor_key.append({"area": e[0], "fields": names})
stats["odbor_key"] = odbor_key
stats.pop("field_members", None)

print("odbor groups", len(rows), "sum n", sum(e[1] for e in rows))
for e in rows[:8]:
	print("odbor top", e[0], "n", e[1], "min", e[2], "avg", e[3], "max", e[4], "median", e[5])


PLACE_LABELS = ["Slovensko", "zahraničie"]
place_h = {k: [] for k in PLACE_LABELS}
for person in alllst:
	c = str(person.get("country") or "").strip()
	bucket = "Slovensko" if c == "Slovensko" else PLACE_LABELS[1]
	place_h[bucket].append(int(person["hindex"]))

place_rows = []
for name in PLACE_LABELS:
	hs = place_h[name]
	n = len(hs)
	if n == 0:
		place_rows.append((name, 0, 0, 0.0, 0))
	else:
		place_rows.append((name, n, min(hs), round(sum(hs) / float(n), 1), max(hs)))

stats["place"] = "[" + ",".join([_js_str(e[0]) for e in place_rows]) + "]"
stats["placeCount"] = "[" + ",".join([str(e[1]) for e in place_rows]) + "]"
stats["placeMin"] = "[" + ",".join([_js_num(e[2]) for e in place_rows]) + "]"
stats["placeAvg"] = "[" + ",".join([_js_num(e[3]) for e in place_rows]) + "]"
stats["placeMax"] = "[" + ",".join([_js_num(e[4]) for e in place_rows]) + "]"
print("place", [(e[0], e[1], e[2], e[3], e[4]) for e in place_rows])


def person_card_id(person):
	return ":".join([
		str(person.get("last") or ""),
		str(person.get("countryurl") or ""),
		str(person.get("affiliationurl") or ""),
		str(person.get("cityurl") or ""),
		str(person.get("positionurl") or ""),
		str(person.get("fieldurl") or ""),
		str(person.get("sexurl") or ""),
	])

# City markers from Nominatim cache. No network here.
city_counts = {}
for person in alllst:
	city = (person.get("city") or "").strip()
	country = (person.get("country") or "").strip()
	key = city + " | " + country
	if key not in city_counts:
		city_counts[key] = {
			"city": city,
			"country": country,
			"cityurl": person.get("cityurl") or repl(city.replace(" ","_")),
			"n": 0,
		}
	city_counts[key]["n"] += 1

coords_cache = {}
_coords_path = os.path.join("_data", "city_coords.yaml")
if os.path.exists(_coords_path):
	with open(_coords_path) as _cf:
		loaded = yaml.safe_load(_cf) or {}
		if isinstance(loaded, dict):
			coords_cache = loaded

def _coords_for(city, country, key):
	rec = coords_cache.get(key)
	if isinstance(rec, dict) and rec.get("lat") is not None and rec.get("lon") is not None:
		return rec
	for rec in coords_cache.values():
		if not isinstance(rec, dict):
			continue
		if rec.get("city") == city and rec.get("country") == country:
			return rec
	return {}

city_js = []
skipped_cities = []
for key, info in sorted(city_counts.items(), key=lambda e: (-e[1]["n"], repl(e[1]["city"]).lower(), repl(e[1]["country"]).lower())):
	rec = _coords_for(info["city"], info["country"], key)
	lat, lon = rec.get("lat"), rec.get("lon")
	if lat is None or lon is None:
		skipped_cities.append("%s / %s (n=%d)" % (info["city"], info["country"], info["n"]))
		continue
	city_js.append("{name:%s,country:%s,count:%d,lat:%s,lon:%s,url:%s}" % (
		_js_str(info["city"]),
		_js_str(info["country"]),
		info["n"],
		str(float(lat)),
		str(float(lon)),
		_js_str(info["cityurl"]),
	))
stats["city_markers"] = "[" + ",".join(city_js) + "]"
print("city markers", len(city_js), "skipped", len(skipped_cities))
for s in skipped_cities:
	print("city skip", s)

# Slovak institution markers (city coords + slight jitter when stacked).
sk_inst = {}
for person in alllst:
	if str(person.get("country") or "").strip() != "Slovensko":
		continue
	aff = (person.get("affiliation") or "").strip() or "neuvedené"
	city = (person.get("city") or "").strip()
	key = aff + " | " + city
	if key not in sk_inst:
		sk_inst[key] = {
			"name": aff,
			"city": city,
			"url": person.get("affiliationurl") or repl(aff.replace(" ", "_")),
			"names": [],
		}
	pname = person.get("name") or person.get("last") or ""
	if pname:
		sk_inst[key]["names"].append({
			"name": pname,
			"h": int(person.get("hindex") or 0),
		})

sk_rows = []
for key, info in sk_inst.items():
	rec = _coords_for(info["city"], "Slovensko", info["city"] + " | Slovensko")
	lat, lon = rec.get("lat"), rec.get("lon")
	if lat is None or lon is None:
		print("inst skip", info["name"], "/", info["city"], "n", len(info["names"]))
		continue
	info["lat"] = float(lat)
	info["lon"] = float(lon)
	info["names"] = sorted(
		info["names"],
		key=lambda e: (-int(e["h"]), repl(e["name"]).lower()),
	)
	sk_rows.append(info)

from collections import defaultdict
_buckets = defaultdict(list)
for info in sk_rows:
	_buckets[(round(info["lat"], 3), round(info["lon"], 3))].append(info)
for (blat, blon), items in _buckets.items():
	if len(items) <= 1:
		continue
	rad = 0.035 + 0.008 * min(len(items), 10)
	coslat = max(0.35, math.cos(math.radians(blat)))
	for i, info in enumerate(items):
		ang = 2.0 * math.pi * i / len(items)
		info["lat"] = blat + rad * math.cos(ang)
		info["lon"] = blon + (rad * math.sin(ang)) / coslat

sk_rows.sort(key=lambda e: (-len(e["names"]), repl(e["name"]).lower()))
sk_js = []
for info in sk_rows:
	names_js = "[" + ",".join("{name:%s,h:%d}" % (_js_str(e["name"]), int(e["h"])) for e in info["names"]) + "]"
	sk_js.append("{name:%s,city:%s,count:%d,lat:%s,lon:%s,url:%s,names:%s}" % (
		_js_str(info["name"]),
		_js_str(info["city"]),
		len(info["names"]),
		str(info["lat"]),
		str(info["lon"]),
		_js_str(info["url"]),
		names_js,
	))
stats["sk_institutions"] = "[" + ",".join(sk_js) + "]"
print("sk institutions", len(sk_js))

# Record holders: highest h-index per area and per birth decade.
# alllst is already sorted by (-hindex, last); first at a given h wins.
area_best = {}
area_ties = {}
for person in alllst:
	area = person.get("area") or "ostatné"
	h = int(person["hindex"])
	cur = area_best.get(area)
	if cur is None:
		area_best[area] = person
		area_ties[area] = [person]
	elif h == int(cur["hindex"]):
		area_ties[area].append(person)

area_rec_rows = []
for area, person in area_best.items():
	pname = person.get("name") or person.get("last") or ""
	area_rec_rows.append((int(person["hindex"]), repl(area).lower(), area, person, pname))
area_rec_rows.sort(key=lambda e: (-e[0], e[1]))
area_rec_js = []
for h, _k, area, person, pname in area_rec_rows:
	area_rec_js.append("{name:%s,h:%d,id:%s,area:%s}" % (
		_js_str(pname),
		h,
		_js_str(person_card_id(person)),
		_js_str(area),
	))
	tied = area_ties.get(area) or [person]
	if len(tied) > 1:
		print("record area TIE", area, [(p.get("name"), p.get("hindex")) for p in tied])
	else:
		print("record area", area, pname, h)
stats["record_area"] = "[" + ",".join(area_rec_js) + "]"

decade_best = {}
decade_ties = {}
decade_order = []
for person in alllst:
	y = parse_year(person.get("year"))
	if y is None:
		continue
	dec = (y // 10) * 10
	label = str(dec) + "s"
	h = int(person["hindex"])
	cur = decade_best.get(label)
	if cur is None:
		decade_best[label] = person
		decade_ties[label] = [person]
		decade_order.append(label)
	elif h == int(cur["hindex"]):
		decade_ties[label].append(person)

decade_order = sorted(set(decade_order), key=lambda s: int(s[:-1]))
decade_rec_js = []
for label in decade_order:
	person = decade_best[label]
	pname = person.get("name") or person.get("last") or ""
	decade_rec_js.append("{name:%s,h:%d,id:%s,decade:%s}" % (
		_js_str(pname),
		int(person["hindex"]),
		_js_str(person_card_id(person)),
		_js_str(label),
	))
	tied = decade_ties.get(label) or [person]
	if len(tied) > 1:
		print("record decade TIE", label, [(p.get("name"), p.get("hindex")) for p in tied])
	else:
		print("record decade", label, pname, person["hindex"])
stats["record_decade"] = "[" + ",".join(decade_rec_js) + "]"


# --- Connection indexes for Súvislosti page (data-driven) ---
def _member_brief(person):
	brief = {
		"name": person.get("name") or person.get("last") or "",
		"last": person.get("last") or "",
		"hindex": int(person.get("hindex") or 0),
		"field": person.get("field") or "",
		"area": person.get("area") or "",
		"affiliation": person.get("affiliation") or "",
		"city": person.get("city") or "",
		"country": person.get("country") or "",
		"img": person.get("img") or "",
		"card_id": person_card_id(person),
		"areaurl": person.get("areaurl") or "",
		"affiliationurl": person.get("affiliationurl") or "",
		"cityurl": person.get("cityurl") or "",
		"countryurl": person.get("countryurl") or "",
	}
	if person.get("hindex_frozen"):
		brief["hindex_frozen"] = True
		if person.get("hindex_frozen_note"):
			brief["hindex_frozen_note"] = person["hindex_frozen_note"]
	return brief

def _build_conn(groups, label_key, url_key, min_count):
	rows = []
	for label, members in groups.items():
		if len(members) < min_count:
			continue
		members_sorted = sorted(members, key=lambda e: (-int(e["hindex"]), repl(e["last"]).lower(), repl(e["name"]).lower()))
		url = members_sorted[0].get(url_key) or repl(str(label).replace(" ", "_"))
		rows.append({
			"label": label,
			"url": url,
			"count": len(members_sorted),
			"members": members_sorted,
		})
	rows.sort(key=lambda e: (-e["count"], repl(e["label"]).lower()))
	return rows

by_area, by_aff, by_city, by_country = {}, {}, {}, {}
for person in alllst:
	m = _member_brief(person)
	area = (person.get("area") or "ostatné").strip() or "ostatné"
	aff = (person.get("affiliation") or "").strip() or "neuvedené"
	city = (person.get("city") or "").strip() or "neuvedené"
	country = (person.get("country") or "").strip() or "neuvedené"
	by_area.setdefault(area, []).append(m)
	by_aff.setdefault(aff, []).append(m)
	by_city.setdefault(city, []).append(m)
	by_country.setdefault(country, []).append(m)

# areas: always show; affiliation/city: count>=2; countries: count>=1
stats["conn_areas"] = _build_conn(by_area, "area", "areaurl", 1)
stats["conn_affiliations"] = _build_conn(by_aff, "affiliation", "affiliationurl", 2)
stats["conn_cities"] = _build_conn(by_city, "city", "cityurl", 2)
stats["conn_countries"] = _build_conn(by_country, "country", "countryurl", 1)
print("conn areas", len(stats["conn_areas"]),
	"affiliations", len(stats["conn_affiliations"]),
	"cities", len(stats["conn_cities"]),
	"countries", len(stats["conn_countries"]))

# Date of the latest weekly (Sunday) h-index refresh, shown in the footer as
# "Aktualizované D. M. YYYY." (appended to the footer-maintainer line).
# Two sources, take the later one:
#  1) author date of the latest commit "cron: update H-values" (reliable history, but the
#     Sunday routine commits AFTER running process.py, so on that run it is a week old);
#  2) the newest people/*.yaml last_update that falls on a Sunday (the h-index updater
#     stamps last_update=today on every refreshed person, so this is already today's
#     date while the Sunday routine runs; weekday edits are ignored).
import datetime as _dt
import subprocess as _sp
def _h_updated_date():
	cands = []
	try:
		out = _sp.run(["git", "log", "-1", "--format=%ad", "--date=short",
			"--grep=^cron: update H-values"], capture_output=True, text=True, timeout=20).stdout.strip()
		if out:
			cands.append(_dt.date.fromisoformat(out))
	except Exception as _e:
		print("h_updated: git log failed", _e)
	for _y in glob.glob("./people/*.yaml"):
		try:
			with open(_y) as _f:
				_lu = str((yaml.safe_load(_f) or {}).get("last_update") or "")
			_d = _dt.date.fromisoformat(_lu[:10])
			if _d.weekday() == 6:
				cands.append(_d)
		except Exception:
			pass
	return max(cands) if cands else None
_hu = _h_updated_date()
if _hu:
	stats["h_updated"] = "%d. %d. %d" % (_hu.day, _hu.month, _hu.year)
	stats["h_updated_iso"] = _hu.isoformat()
print("h_updated", stats.get("h_updated"))

# Oblasť menu, rendered server-side in its final Slovak alphabetical order ("ch" after
# "h") with per-area counts (primary or secondary area), so the menu never gets
# re-built or re-counted by JS after the first paint (no visible blink).
def _sk_key(s):
	s = unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()
	return s.replace('ch', 'h\x7f')
_menu = {}
for person in alllst:
	_menu.setdefault(person["area"], [person["area"], person["areaurl"], 0])
for person in alllst:
	for _a in (person["area"], person.get("area2")):
		if _a and _a in _menu:
			_menu[_a][2] += 1
stats["area_menu"] = [{"name": n, "url": u, "n": c} for n, u, c in sorted(_menu.values(), key=lambda v: _sk_key(v[0]))]
print("area_menu", [(m["name"], m["n"]) for m in stats["area_menu"]])

with open(r'_data/page.yaml', 'w') as file:
	documents = yaml.dump(stats, file)


# --- Rodokmeň (/rodokmen/) h-index ---
# Rodokmeň loads /data/h.json at runtime; that file is a Jekyll template rendered from
# _data/all.yaml (the same data as the main list), so it cannot diverge from the list.
# Rodokmeň matches its people by Scholar id (F.sch in its embedded data).
import html as _html
def _scholar_id(url):
	_m = re.search(r'[?&]user=([A-Za-z0-9_-]+)', _html.unescape(str(url or '')))
	return _m.group(1) if _m else None
_h_by_sch = {}
for person in alllst:
	_sid = _scholar_id(person.get("scholar"))
	if not _sid:
		print("rodokmen: no Scholar id for", person.get("name"))
		continue
	if _sid in _h_by_sch and _h_by_sch[_sid] != int(person["hindex"]):
		print("rodokmen: WARNING duplicate Scholar id", _sid, person.get("name"))
	_h_by_sch[_sid] = int(person["hindex"])

# Belt and braces: also refresh the h-index embedded in rodokmen/index.html (the
# fallback Rodokmeň shows if /data/h.json cannot be fetched). Only the digits of
# "F":{"h":NN,...,"sch":"ID"...} change; the rest of the file stays byte-identical.
_rk = os.path.join("rodokmen", "index.html")
if os.path.exists(_rk):
	with open(_rk, encoding="utf-8") as _f:
		_rk_old = _f.read()
	_rk_changes = []
	def _rk_sub(m):
		_new = _h_by_sch.get(m.group(4))
		if _new is None:
			print("rodokmen: Scholar id not on the main list:", m.group(4), "(keeping h=%s)" % m.group(2))
			return m.group(0)
		if int(m.group(2)) != _new:
			_rk_changes.append((m.group(4), int(m.group(2)), _new))
		return m.group(1) + str(_new) + m.group(3) + m.group(4) + m.group(5)
	_rk_new = re.sub(r'("F":\{"h":)(\d+)(,[^{}]*?"sch":")([^"]+)(")', _rk_sub, _rk_old)
	if _rk_new != _rk_old:
		with open(_rk, "w", encoding="utf-8") as _f:
			_f.write(_rk_new)
	print("rodokmen embedded h updated", _rk_changes)
 






'''
for k in countries:
	countries[k] = sorted(countries[k],key= lambda e: -int(e['hindex']))
	countrycode = repl(k.replace(" ","_"))
	with open(r'_data/country_%s.yaml'%countrycode, 'w') as file:
			documents = yaml.dump(countries[k], file)

	os.system("sed 's/DATAFILE/country_%s/g' template.style > country_%s.html"%(countrycode,countrycode))




for k in institutions:
	institutions[k] = sorted(institutions[k],key= lambda e: -int(e['hindex']))
	affcode = repl(k.replace(" ","_"))
	print(affcode)

	with open(r'_data/institution_%s.yaml'%affcode, 'w') as file:
			documents = yaml.dump(institutions[k], file)
	os.system("sed 's/DATAFILE/institution_%s/g' template.style > affiliation_%s.html"%(affcode,affcode))

os.system("sed 's/DATAFILE/all/g' template.style > index.html")
'''
