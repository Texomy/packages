# Texomy packages

Shared Texomy specs: the values, codes and geography that documents of many kinds state. Each folder is a
package with its `texomy.json`. An agent that writes a spec takes these types instead of declaring its own.

## Values

| Package | Folder | What it reads |
|---|---|---|
| `texomy.common` | [`common`](common) | numbers, percentages, currencies, money, dates (month first or day first), times, spans of time, phone numbers, emails, masses, lengths, areas, volumes, temperatures |

## Values in other languages

Numbers, percentages, money and dates as a language writes them, under the type names and with the values of
`texomy.common`: a spec changes its language by the package it names. A document in two languages takes the
types of one as subtypes of the other's, and the result says which read a value:

```yaml
$imports:
  - 'common:dates'
  - 'fr:dates': [ { Date: 'Date::Fr' } ]
```

`scripts/languages.py` generates these packages from one table: change the table or the script, not the
generated specs, which the next run writes anew.

| Package | Folder | What it reads |
|---|---|---|
| `texomy.common.de` | [`common-de`](common-de) | German: 1.234,56, 19 %, 1.234,56 €, 19. Dezember 2024, 19.12.2024 |
| `texomy.common.fr` | [`common-fr`](common-fr) | French: 1 234,56, 20 %, 1 234,56 €, 19 décembre 2024, 19/12/2024 |
| `texomy.common.es` | [`common-es`](common-es) | Spanish: 1.234,56, 21 %, 1.234,56 €, 19 de diciembre de 2024, 19/12/2024 |
| `texomy.common.it` | [`common-it`](common-it) | Italian: 1.234,56, 22 %, € 1.234,56, 19 dicembre 2024, 19/12/2024 |
| `texomy.common.nl` | [`common-nl`](common-nl) | Dutch: 1.234,56, 21%, € 1.234,56, 19 december 2024, 19-12-2024 |
| `texomy.common.pt` | [`common-pt`](common-pt) | Portuguese: 1.234,56, 23 %, 1.234,56 €, 19 de dezembro de 2024, 19/12/2024 |
| `texomy.common.pl` | [`common-pl`](common-pl) | Polish: 1 234,56, 23%, 1 234,56 zł, 19 grudnia 2024 r., 19.12.2024 |
| `texomy.common.uk` | [`common-uk`](common-uk) | Ukrainian: 1 234,56, 20%, 1 234,56 грн, 19 грудня 2024 р., 19.12.2024 |
| `texomy.common.sv` | [`common-sv`](common-sv) | Swedish: 1 234,56, 25 %, 1 234,56 kr, 19 december 2024, 2024-12-19 |
| `texomy.common.da` | [`common-da`](common-da) | Danish: 1.234,56, 25 %, 1.234,56 kr., 19. december 2024, 19.12.2024 |
| `texomy.common.nb` | [`common-nb`](common-nb) | Norwegian: 1 234,56, 25 %, 1 234,56 kr, 19. desember 2024, 19.12.2024 |
| `texomy.common.cs` | [`common-cs`](common-cs) | Czech: 1 234,56, 21 %, 1 234,56 Kč, 19. prosince 2024, 19.12.2024 |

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

A version of a package is a git tag named after its folder: version `1.0.0` of `texomy.common` is
the folder `common` at the tag `common/v1.0.0`. A published version never changes.

A project names the package and its version in its `texomy.json`, under the alias its modules import:

```json
{ "dependencies": { "common": "texomy.common:1.0.0" } }
```

```yaml
$imports: [ 'common:dates', 'common:money' ]
```

## Publishing a version

1. Change the package and run its tests: `cd common && texomy test . --root .`
2. Raise `version` in its `texomy.json` and merge into `main`.
3. Tag the merge with the folder and the version, and push the tag:

   ```sh
   git tag common/v1.1.0
   git push origin common/v1.1.0
   ```

The [Test](.github/workflows/test.yml) workflow runs the tests of every package on each pull request
and push to `main`.

`scripts/geo.sh` regenerates the geography packages from Unicode CLDR and GeoNames; GeoNames changes
daily, so review the diff and publish a new version of each package that changed.

## License

The specs are licensed under the [Apache License 2.0](LICENSE). The geography packages contain data
from Unicode CLDR and GeoNames under their own licenses; see the `NOTICE.md` of each package.
