# Texomy packages

Shared Texomy specs: the values, codes and geography that documents of many kinds state. Each folder is a
package with its `texomy.json`. An agent that writes a spec takes these types instead of declaring its own.

## Values

| Package | Folder | What it reads |
|---|---|---|
| `texomy.common` | [`common`](common) | what any language writes the same way: currencies by ISO code or sign, phone numbers, e-mail and web addresses |

## Values by language

Numbers, percentages, money and dates as a language writes them. Every package gives the same type names and
the same values, so a spec changes its language by the package it names. A document in two languages takes the
types of one as subtypes of the other's, and the result says which read a value:

```yaml
$imports:
  - 'en:dates'
  - 'fr:dates': [ { Date: 'Date::Fr' } ]
```

`texomy.lang.en` is written by hand and also reads times, spans of time and measures.

`scripts/languages.py` generates the other packages from one table: change the table or the script, not the
generated specs, which the next run writes anew.

| Package | Folder | What it reads |
|---|---|---|
| `texomy.lang.en` | [`lang-en`](lang-en) | English: 1,234.56, 20%, $1,234.56, December 19, 2024, 12/19/2024 or day first 19/12/2024, 3:30 PM, 30 days, 12 kg |
| `texomy.lang.de` | [`lang-de`](lang-de) | German: 1.234,56, 19 %, 1.234,56 €, 19. Dezember 2024, 19.12.2024 |
| `texomy.lang.fr` | [`lang-fr`](lang-fr) | French: 1 234,56, 20 %, 1 234,56 €, 19 décembre 2024, 19/12/2024 |
| `texomy.lang.es` | [`lang-es`](lang-es) | Spanish: 1.234,56, 21 %, 1.234,56 €, 19 de diciembre de 2024, 19/12/2024 |
| `texomy.lang.it` | [`lang-it`](lang-it) | Italian: 1.234,56, 22 %, € 1.234,56, 19 dicembre 2024, 19/12/2024 |
| `texomy.lang.nl` | [`lang-nl`](lang-nl) | Dutch: 1.234,56, 21%, € 1.234,56, 19 december 2024, 19-12-2024 |
| `texomy.lang.pt` | [`lang-pt`](lang-pt) | Portuguese: 1.234,56, 23 %, 1.234,56 €, 19 de dezembro de 2024, 19/12/2024 |
| `texomy.lang.pl` | [`lang-pl`](lang-pl) | Polish: 1 234,56, 23%, 1 234,56 zł, 19 grudnia 2024 r., 19.12.2024 |
| `texomy.lang.uk` | [`lang-uk`](lang-uk) | Ukrainian: 1 234,56, 20%, 1 234,56 грн, 19 грудня 2024 р., 19.12.2024 |
| `texomy.lang.sv` | [`lang-sv`](lang-sv) | Swedish: 1 234,56, 25 %, 1 234,56 kr, 19 december 2024, 2024-12-19 |
| `texomy.lang.da` | [`lang-da`](lang-da) | Danish: 1.234,56, 25 %, 1.234,56 kr., 19. december 2024, 19.12.2024 |
| `texomy.lang.nb` | [`lang-nb`](lang-nb) | Norwegian: 1 234,56, 25 %, 1 234,56 kr, 19. desember 2024, 19.12.2024 |
| `texomy.lang.cs` | [`lang-cs`](lang-cs) | Czech: 1 234,56, 21 %, 1 234,56 Kč, 19. prosince 2024, 19.12.2024 |

## Industries

| Package | Folder | What it reads |
|---|---|---|
| `texomy.finance` | [`finance`](finance) | IBANs, BIC codes, payment terms (Net 30, 2/10 Net 30), masked payment cards, EU and UK VAT numbers, US EINs |
| `texomy.logistics` | [`logistics`](logistics) | container numbers, Incoterms, freight classes, package types, SCAC, PRO and tariff codes |

## Geography

| Package | Folder | What it reads |
|---|---|---|
| `texomy.geo.countries` | [`geo-countries`](geo-countries) | country names and ISO codes (Unicode CLDR) |
| `texomy.geo.us` | [`geo-us`](geo-us) | US states, their codes, cities, places like «Austin, TX 78701» (GeoNames) |
| `texomy.geo.ca` | [`geo-ca`](geo-ca) | Canadian provinces, their codes, cities, places (GeoNames) |

## Versions

A version of a package is a git tag named after its folder: version `1.0.0` of `texomy.lang.en` is
the folder `lang-en` at the tag `lang-en/v1.0.0`. A published version never changes.

A project names the package and its version in its `texomy.json`, under the alias its modules import:

```json
{ "dependencies": { "en": "texomy.lang.en:1.0.0" } }
```

```yaml
$imports: [ 'en:dates', 'en:money' ]
```

## Publishing a version

1. Change the package and run its tests: `cd lang-en && texomy test . --root .`
2. Raise `version` in its `texomy.json` and merge into `main`.
3. Tag the merge with the folder and the version, and push the tag:

   ```sh
   git tag lang-en/v1.1.0
   git push origin lang-en/v1.1.0
   ```

The [Test](.github/workflows/test.yml) workflow runs the tests of every package on each pull request
and push to `main`.

`scripts/geo.sh` regenerates the geography packages from Unicode CLDR and GeoNames; GeoNames changes
daily, so review the diff and publish a new version of each package that changed.

## License

The specs are licensed under the [Apache License 2.0](LICENSE). The geography packages contain data
from Unicode CLDR and GeoNames under their own licenses; see the `NOTICE.md` of each package.
