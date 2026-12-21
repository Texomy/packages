#!/usr/bin/env bash
# Generates the geography packages of this repository from public data:
#   geo-countries  country names and ISO codes from Unicode CLDR (pinned release),
#   geo-us         US states, their codes, and US cities of 15,000+ people from GeoNames.
#   geo-ca         Canadian provinces and territories, their codes, and Canadian cities of 15,000+ people.
# Downloads go to a cache folder (TEXOMY_GEO_CACHE, default $TMPDIR/texomy-geo). After a run, review the diff
# and raise the version in the texomy.json of each package that changed.
set -euo pipefail
cd "$(dirname "$0")/.."
CACHE="${TEXOMY_GEO_CACHE:-${TMPDIR:-/tmp}/texomy-geo}"
CLDR=49.0.0
mkdir -p "$CACHE"
fetch() {
  [ -s "$CACHE/$1" ] || curl -sSfL -o "$CACHE/$1" "$2"
}
fetch territories.json "https://raw.githubusercontent.com/unicode-org/cldr-json/$CLDR/cldr-json/cldr-localenames-full/main/en/territories.json"
fetch codeMappings.json "https://raw.githubusercontent.com/unicode-org/cldr-json/$CLDR/cldr-json/cldr-core/supplemental/codeMappings.json"
fetch LICENSE-CLDR "https://raw.githubusercontent.com/unicode-org/cldr-json/$CLDR/LICENSE"
fetch admin1CodesASCII.txt https://download.geonames.org/export/dump/admin1CodesASCII.txt
fetch cities15000.zip https://download.geonames.org/export/dump/cities15000.zip
[ -s "$CACHE/cities15000.txt" ] || unzip -oq "$CACHE/cities15000.zip" -d "$CACHE"

python3 - "$CACHE" "$CLDR" <<'EOF'
import json, pathlib, re, sys, unicodedata

cache, cldr = pathlib.Path(sys.argv[1]), sys.argv[2]
packages = pathlib.Path('.')

# Names that documents use besides the CLDR display names.
EXTRA = {
    'AE': ['UAE'],
    'BN': ['Brunei Darussalam'],
    'BO': ['Plurinational State of Bolivia'],
    'BS': ['The Bahamas'],
    'CD': ['Democratic Republic of the Congo', 'DR Congo', 'DRC'],
    'CG': ['Republic of the Congo'],
    'FM': ['Federated States of Micronesia'],
    'GB': ['Great Britain', 'Britain', 'United Kingdom of Great Britain and Northern Ireland'],
    'GM': ['The Gambia'],
    'IR': ['Islamic Republic of Iran'],
    'KP': ["Democratic People's Republic of Korea"],
    'KR': ['Republic of Korea'],
    'LA': ["Lao People's Democratic Republic"],
    'MD': ['Republic of Moldova'],
    'MK': ['Macedonia'],
    'MM': ['Burma'],
    'MO': ['Macau'],
    'NL': ['The Netherlands', 'Holland'],
    'PS': ['State of Palestine'],
    'RU': ['Russian Federation'],
    'SY': ['Syrian Arab Republic'],
    'TZ': ['United Republic of Tanzania'],
    'UM': ['United States Minor Outlying Islands'],
    'US': ['United States of America', 'USA', 'U.S.A.', 'U.S.'],
    'VA': ['Holy See', 'Vatican'],
    'VE': ['Bolivarian Republic of Venezuela'],
    'VI': ['United States Virgin Islands'],
    'VN': ['Viet Nam'],
}
SKIP = re.compile('AA|Q[M-Z]|X[A-Z]|ZZ|EU|EZ|UN')

def fold(text):
    text = text.replace('’', "'")
    return ''.join(c for c in unicodedata.normalize('NFKD', text) if not unicodedata.combining(c))

def variants(name):
    """The spellings of one name: as written, with words for symbols, without accents and parentheses."""
    forms = {name}
    if m := re.fullmatch(r'(.+?) \((.+)\)(.*)', name):
        forms.add(m[1] + m[3])
    for form in list(forms):
        forms.add(form.replace(' & ', ' and ').replace('St. ', 'Saint '))
    forms |= {fold(form) for form in forms}
    return forms

def specific_first(items, texts=lambda item: [item]):
    """The items in their order, but one whose text goes on from a whole text of another, after the end of a
    word, stands before it: of the patterns of a type and of its subtypes the first that matches is taken."""
    owner = {text: at for at, item in enumerate(items) for text in texts(item)}
    after = [set() for _ in items]
    for at, item in enumerate(items):
        for text in texts(item):
            for cut in range(1, len(text)):
                short = owner.get(text[:cut])
                if short not in (None, at) and not (text[cut - 1].isalnum() and text[cut].isalnum()):
                    after[short].add(at)
    order, placed = [], set()
    def place(at, path=()):
        if at in placed or at in path:
            return
        for first in sorted(after[at]):
            place(first, (*path, at))
        placed.add(at)
        order.append(items[at])
    for at in range(len(items)):
        place(at)
    return order

def spellings(names):
    forms = set()
    for name in names:
        for form in variants(name):
            forms |= {form, form.upper()}
    return specific_first(sorted(forms, key=lambda f: (f.lower(), f)))

def type_name(name):
    words = re.split(r"[^A-Za-z0-9]+", fold(name.replace(' & ', ' and ').replace('St. ', 'Saint ')))
    return ''.join(w[:1].upper() + w[1:] for w in words if w)

def regex(text):
    """A literal pattern for the text; either apostrophe matches."""
    return re.sub(r"['’]", "['’]", re.sub(r'([.()\[\]{}*+?|^$\\])', r'\\\1', text))

def quote(text):
    return "'" + text.replace("'", "''") + "'"

def flow(items, indent, width=110):
    """A YAML flow list wrapped to the width."""
    lines, line = [], ''
    for item in items:
        piece = (', ' if line else '') + item
        if line and len(indent) + 2 + len(line) + len(piece) > width:
            lines.append(line + ',')
            line = item
        else:
            line += piece
    lines.append(line)
    if len(lines) == 1:
        return '[ ' + lines[0] + ' ]'
    return '[\n' + '\n'.join(indent + '  ' + l for l in lines) + '\n' + indent + ']'

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(f'wrote {path}')

cldr_license = (cache / 'LICENSE-CLDR').read_text().strip()

# Countries
names = json.loads((cache / 'territories.json').read_text())['main']['en']['localeDisplayNames']['territories']
codes = json.loads((cache / 'codeMappings.json').read_text())['supplemental']['codeMappings']
countries = []
for code, mapping in codes.items():
    if not re.fullmatch('[A-Z]{2}', code) or SKIP.fullmatch(code) or code not in names:
        continue
    if '_numeric' not in mapping or '_alpha3' not in mapping:
        continue
    main = names[code]
    short = names.get(f'{code}-alt-short')
    alts = [v for k, v in names.items() if k.startswith(f'{code}-alt-')]
    named = short if short and (' SAR ' in main or '(' in main) else main
    countries.append((type_name(named), code, mapping['_alpha3'], [main, *alts, *EXTRA.get(code, [])]))
countries.sort()
assert len({c[0] for c in countries}) == len(countries), 'country type names collide'
# A spelling that two countries share stays with the first of them.
taken = set()
for at, (name, code, alpha3, spelled) in enumerate(countries):
    own = [s for s in spellings(spelled) if s not in taken]
    taken |= set(own)
    countries[at] = (name, code, alpha3, own)
countries = specific_first(countries, lambda c: c[3])

out = ['# Countries and territories by their English names: Ukraine, United States, Côte d’Ivoire, UNITED KINGDOM.',
       '# The value is the ISO 3166-1 alpha-2 code. Names match as written or in capitals, with or without accents.',
       '', "$find: [ 'Country' ]", '', 'Country:']
for name, code, alpha3, spelled in countries:
    pats = flow([quote(regex(s)) for s in spelled], '  ')
    out.append(f"  {name}: {{ $patterns: {pats}, $value: '{code}' }}")
write(packages / 'geo-countries' / 'countries.yml', '\n'.join(out) + '\n')

out = ['# Country codes from ISO 3166-1: UA, UKR, US, USA. The value is the alpha-2 code. Two capital letters',
       '# also spell ordinary words (IN, IT, NO), so import this module where codes are expected.',
       '', "$find: [ 'CountryCode' ]", '', 'CountryCode:']
for name, code, alpha3, _ in countries:
    out.append(f"  {name}: {{ $patterns: [ '{code}', '{alpha3}' ], $value: '{code}' }}")
write(packages / 'geo-countries' / 'codes.yml', '\n'.join(out) + '\n')

manifest = {'name': 'texomy.geo.countries', 'version': '1.0.0', 'texomy': 1,
            'description': 'Countries and territories of the world by their English names and ISO 3166-1 codes.'}
write(packages / 'geo-countries' / 'texomy.json', json.dumps(manifest, indent=2) + '\n')
write(packages / 'geo-countries' / 'NOTICE.md',
      f'# Sources\n\nCountry names and codes come from Unicode CLDR {cldr} (cldr-json), under this license:\n\n'
      f'```\n{cldr_license}\n```\n')

# Countries with their states or provinces, cities and places
NOT_CITIES = ('PPLX', 'PPLH', 'PPLQ', 'PPLW')
GEONAMES = ('come from GeoNames (https://www.geonames.org), files `admin1CodesASCII.txt` and `cities15000.zip`, '
            'licensed under Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/). The cities '
            'are the populated places of 15,000 people or more, without sections of other places.')

def country(c):
    folder, kind, field = packages / c['folder'], c['kind'], c['field']
    regions = {}
    for line in (cache / 'admin1CodesASCII.txt').read_text().splitlines():
        key, name, _, _ = line.split('\t')
        if key.startswith(c['iso'] + '.'):
            regions[c['codes'].get(name, key[3:])] = name
    assert len(regions) == c['count'], len(regions)
    cities = set()
    for line in (cache / 'cities15000.txt').read_text().splitlines():
        row = line.split('\t')
        if row[8] == c['iso'] and row[7] not in NOT_CITIES:
            cities |= {row[1], row[2]}
    # Names addresses write that GeoNames gives in another form.
    cities |= set(c.get('cities', []))
    ordered = sorted(regions.items(), key=lambda r: r[1])
    ordered = specific_first(ordered, lambda r: spellings([r[1], *c.get('extra', {}).get(r[0], [])]))

    out = [*c['regions_doc'], '', f"$find: [ '{kind}' ]", '', f'{kind}:']
    for code, name in ordered:
        names = [name, *c.get('extra', {}).get(code, [])]
        pats = flow([quote(regex(n)) for n in spellings(names)], '  ')
        out.append(f"  {type_name(name)}: {{ $patterns: {pats}, $value: '{code}' }}")
    write(folder / c['regions_file'], '\n'.join(out) + '\n')

    out = [*c['codes_doc'], '', f"$find: [ '{kind}Code' ]", '', f'{kind}Code:']
    for code, name in ordered:
        out.append(f"  {type_name(name)}: {{ $patterns: '{code}', $value: '{code}' }}")
    write(folder / 'codes.yml', '\n'.join(out) + '\n')

    out = [*c['cities_doc'], '', "$find: [ 'City' ]", '', 'City:',
           '  $patterns: ' + flow([quote(regex(n)) for n in specific_first(sorted(cities))], '  ')]
    write(folder / 'cities.yml', '\n'.join(out) + '\n')

    post, post_field = c['postal']
    codes_list = flow([quote(code) for code in sorted(regions)], '        ')
    write(folder / 'places.yml', f"""{c['places_doc']}

$imports: [ '{c['regions_file'][:-4]}', 'cities' ]

$find: [ 'Place' ]

Place:
  $local:
    {kind}:
      Code:
        $patterns: {codes_list}
    {post_field.title().replace('code', 'Code')}: '{post}'
  $fields: {{ city: City, {field}: {kind}, {post_field}: {post_field.title().replace('code', 'Code')} }}
  $patterns: '#{{city}}, #{{{field}}}( +#{{{post_field}}})?'
  $value: {{ city: '#{{city}}', {field}: '#{{{field}}}', {post_field}: '[#{{{post_field}}}]' }}
""")
    write(folder / 'texomy.json', json.dumps(c['manifest'], indent=2) + '\n')
    write(folder / 'NOTICE.md', f"# Sources\n\n{c['notice']} {GEONAMES} {c['codes_note']}\n")

country({
    'iso': 'US', 'folder': 'geo-us', 'kind': 'State', 'field': 'state', 'count': 51, 'codes': {},
    'regions_file': 'states.yml',
    'regions_doc': ['# US states and the District of Columbia by name: Texas, NEW YORK. The value is the USPS code.',
                    '# Two-letter codes such as TX are in codes.yml and, next to a city, in places.yml.'],
    'codes_doc': ['# USPS codes of the US states and the District of Columbia: TX, NY, DC. The value is the code. Two capital',
                  '# letters also spell words and other abbreviations (IN, OR, MD, CO), so import this module where codes',
                  '# are expected. A city with its state, see places.yml, reads the codes without this module.'],
    'cities_doc': ["# US cities, towns and villages of 15,000 people or more: Austin, Winston-Salem, Coeur d'Alene.",
                   '# Many of these names are also ordinary words or names of people (Commerce, Mission, Florence); a place',
                   '# with its state, see places.yml, is a safer match.'],
    'cities': ['New York'],
    'postal': (r'\d{5}(-\d{4})?', 'zip'),
    'places_doc': '# A city with its state and an optional ZIP code: Austin, TX 78701; Dallas, Texas; Salem, OR 97301-1234.',
    'manifest': {'name': 'texomy.geo.us', 'version': '1.0.0', 'texomy': 1,
                 'description': 'US states, cities of 15,000 people or more, and places written as city, state and ZIP code.'},
    'notice': 'State names and the cities',
    'codes_note': 'State codes are the USPS abbreviations.',
})

country({
    'iso': 'CA', 'folder': 'geo-ca', 'kind': 'Province', 'field': 'province', 'count': 13,
    'codes': {'Alberta': 'AB', 'British Columbia': 'BC', 'Manitoba': 'MB', 'New Brunswick': 'NB',
              'Newfoundland and Labrador': 'NL', 'Northwest Territories': 'NT', 'Nova Scotia': 'NS', 'Nunavut': 'NU',
              'Ontario': 'ON', 'Prince Edward Island': 'PE', 'Quebec': 'QC', 'Saskatchewan': 'SK', 'Yukon': 'YT'},
    'extra': {'QC': ['Québec'], 'NL': ['Newfoundland'], 'YT': ['Yukon Territory']},
    'regions_file': 'provinces.yml',
    'regions_doc': ['# Canadian provinces and territories by name: Ontario, Québec, NOVA SCOTIA. The value is the Canada Post',
                    '# code. Two-letter codes such as ON are in codes.yml and, next to a city, in places.yml.'],
    'codes_doc': ['# Canada Post codes of the provinces and territories: ON, QC, BC. The value is the code. Two capital',
                  '# letters also spell words and other abbreviations (ON, PE, NS), so import this module where codes are',
                  '# expected. A city with its province, see places.yml, reads the codes without this module.'],
    'cities_doc': ['# Canadian cities and towns of 15,000 people or more: Toronto, Montréal, Montreal, Trois-Rivières.',
                   '# Some of these names are also ordinary words or names of people (Orangeville, Victoria); a place with',
                   '# its province, see places.yml, is a safer match.'],
    'postal': (r'[A-Z]\d[A-Z] ?\d[A-Z]\d', 'postalCode'),
    'places_doc': '# A city with its province and an optional postal code: Toronto, ON M5V 3L9; Montréal, Québec; Halifax, NS B3H4R2.',
    'manifest': {'name': 'texomy.geo.ca', 'version': '1.0.0', 'texomy': 1,
                 'description': 'Canadian provinces and territories, cities of 15,000 people or more, and places written as city, province and postal code.'},
    'notice': 'Province names and the cities',
    'codes_note': 'Province codes are the Canada Post abbreviations.',
})

EOF
