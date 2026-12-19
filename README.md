# Texomy packages

Shared Texomy specs: values and geography that documents of many kinds state. Each folder is a
package with its `texomy.json`.

| Package | Folder | What it reads |
|---|---|---|
| `texomy.common` | [`common`](common) | numbers, percentages, currencies, money, dates, times, contact details, masses |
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
