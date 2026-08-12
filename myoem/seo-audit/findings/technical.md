# Technical SEO Findings — myoem.de

## Crawl summary

- Pages crawled: 500 (sitemap declares 535)
- HTTP status: 200 x 500 — no 4xx, no 5xx, no redirect chains
- Indexable: 288  |  noindex: 212 (42%)
- Canonical present: 500 / 500
- Cloaking check: Googlebot response byte-identical to browser

## Redirects — all single-hop and correct

| From | Status | To |
|---|---|---|
| `http://myoem.de/` | 301 | `https://myoem.de/` |
| `https://www.myoem.de/` | 301 | `https://myoem.de/` |
| `https://myoem.de/index.php` | 301 | `https://myoem.de/` |
| unknown path | 404 | hard 404, correct |

## Security headers — none present

| Header | Status |
|---|---|
| `Strict-Transport-Security` | missing |
| `Content-Security-Policy` | missing |
| `X-Content-Type-Options` | missing |
| `X-Frame-Options` | missing |
| `Referrer-Policy` | missing |
| `Permissions-Policy` | missing |

## Caching

- All HTML responses: `Cache-Control: no-store, no-cache, must-revalidate`
- `cf-cache-status: DYNAMIC` — Cloudflare edge-caches no HTML
- Every request reaches the PrestaShop origin

## Sitemap

- Index: `https://myoem.de/1_index_sitemap.xml` (declared in robots.txt)
- Single sub-sitemap: `https://myoem.de/1_de_0_sitemap.xml` — 535 URLs
- `lastmod`: 2026-06-01 (two months stale at audit date)
- `https://myoem.de/sitemap.xml` returns 404 (non-standard location)
- Contains junk URL `https://myoem.de/?controller=cms` which canonicalises to the homepage

## robots.txt issues

1. **Two separate `User-agent: *` groups** — a Cloudflare-managed block followed by the PrestaShop-generated block. Google merges same-agent groups per RFC 9309, but not all crawlers do.
2. **~60 dead rules** — every `Disallow: /*de/...` and `/*en/...` targets a prefix that returns 404. The shop serves German at the root.
3. AI crawler blocks — see `geo.md`.

## noindex URLs submitted in the sitemap (212)

All are product pages serving `<meta name="robots" content="noindex, nofollow">`.

| First path segment | Count |
|---|---|
| `/id-angebote/` | 177 |
| `/gh-angebote/` | 32 |
| `/angebote-preisvergleiche/` | 2 |
| `/windows-11/` | 1 |

### Full list

- `/angebote-preisvergleiche/1680-microsoft-office-365-family-esd.html`
- `/angebote-preisvergleiche/1681-buhl-wiso-steuer-2026-fuer-steuerjahr-2025-web-windows-mac-app-download-version.html`
- `/gh-angebote/1287-microsoft-project-2013-professional-vollversion-esd.html`
- `/gh-angebote/1302-microsoft-windows-10-home-3264-bit-retail-vollversion.html`
- `/gh-angebote/1304-microsoft-windows-11-pro-64-bit-esd.html`
- `/gh-angebote/1305-microsoft-windows-11-home-64-bit-esd.html`
- `/gh-angebote/1306-microsoft-windows-server-2022-standard-64-bit.html`
- `/gh-angebote/1307-microsoft-windows-server-2022-datacenter-64-bit.html`
- `/gh-angebote/1309-microsoft-office-2021-home-and-business-winmac-esd.html`
- `/gh-angebote/1321-windows-11-home.html`
- `/gh-angebote/1327-windows-11-home.html`
- `/gh-angebote/1328-windows-11-home.html`
- `/gh-angebote/1330-windows-11-home.html`
- `/gh-angebote/1353-microsoft-visio-2021-professional-3264-bit-retail-esd.html`
- `/gh-angebote/1354-microsoft-windows-10-professional-3264-bit-multi-esd.html`
- `/gh-angebote/1359-microsoft-windows-server-2019-standard-64-bit-retail-vollversion.html`
- `/gh-angebote/1364-microsoft-office-2019-home-and-student-3264-bit-esd.html`
- `/gh-angebote/1365-microsoft-office-2019-home-and-business-winmac-esd.html`
- `/gh-angebote/1376-microsoft-office-2019-professional-3264-bit-multi-esd.html`
- `/gh-angebote/1377-microsoft-windows-7-home-premium-3264-bit-esd.html`
- `/gh-angebote/1412-adobe-acrobat-pro-2020-vollversion-zweitnutzungsrecht-esd-windows.html`
- `/gh-angebote/1413-adobe-acrobat-standard-2020-vollversion-fuer-windows-zweitnutzungsrecht-esd-neu.html`
- `/gh-angebote/1444-microsoft-office-2016-home-and-business-mac-vollversion.html`
- `/gh-angebote/1445-microsoft-office-2016-home-and-student-3264-bit-esd.html`
- `/gh-angebote/1448-microsoft-visual-studio-2017-professional-vollversion-esd.html`
- `/gh-angebote/1449-microsoft-visio-2013-professional-3264-bit-vollversion-esd.html`
- `/gh-angebote/1450-microsoft-office-2016-home-and-business-3264-bit-vollversion-esd.html`
- `/gh-angebote/1451-microsoft-windows-7-ultimate-vollversion-esd.html`
- `/gh-angebote/1452-microsoft-windows-7-professional-3264-bit-vollversion-esd.html`
- `/gh-angebote/1470-microsoft-windows-81-professional-3264-bit-vollversion.html`
- `/gh-angebote/1585-microsoft-project-2024-professional-accountgebunden-fuer-windows-esd-neu.html`
- `/gh-angebote/1586-microsoft-visio-2024-professional-accountgebunden-fuer-windows-esd-neu.html`
- `/gh-angebote/1587-microsoft-visio-2024-standard-accountgebunden-fuer-windows-esd-neu.html`
- `/gh-angebote/1597-microsoft-office-2024-home-and-business-accountgebunden-fuer-winmac-esd-neu.html`
- `/id-angebote/1228-office-2019-professional.html`
- `/id-angebote/1229-office-2019-home-and-student.html`
- `/id-angebote/1231-office-2019-home-and-student.html`
- `/id-angebote/1232-office-2019-home-and-business.html`
- `/id-angebote/1234-office-2019-home-and-business.html`
- `/id-angebote/1235-microsoft-office-2019-home-and-business-3264-bit-esd.html`
- `/id-angebote/1236-microsoft-outlook-2019-3264-bit-windows.html`
- `/id-angebote/1237-microsoft-visual-studio-2019-professional.html`
- `/id-angebote/1238-microsoft-windows-server-2019-standard-de.html`
- `/id-angebote/1239-windows-server-2019-essentials.html`
- `/id-angebote/1240-windows-10-home.html`
- `/id-angebote/1241-windows-server-2019-standard.html`
- `/id-angebote/1242-windows-10-professional.html`
- `/id-angebote/1243-microsoft-windows-10-home-3264-bit.html`
- `/id-angebote/1244-outlook-2016.html`
- `/id-angebote/1245-office-professional-2016.html`
- `/id-angebote/1246-windows-10-professional.html`
- `/id-angebote/1247-office-home-and-student-2016.html`
- `/id-angebote/1248-office-home-and-business-2016.html`
- `/id-angebote/1249-microsoft-visio-2019-professional-3264-bit.html`
- `/id-angebote/1250-office-2019-home-and-business-mac.html`
- `/id-angebote/1251-office-professional-2010.html`
- `/id-angebote/1252-microsoft-windows-server-2016-standard-de.html`
- `/id-angebote/1253-windows-10-education.html`
- `/id-angebote/1275-office-2019-home-and-business.html`
- `/id-angebote/1276-microsoft-windows-server-2019-essentials-vollversion.html`
- `/id-angebote/1277-microsoft-windows-11-home-vollversion.html`
- `/id-angebote/1278-microsoft-windows-11-pro-64-bit.html`
- `/id-angebote/1279-microsoft-windows-11-pro-64-bit-en.html`
- `/id-angebote/1280-windows-server-2019-datacenter.html`
- `/id-angebote/1281-office-2021-home-and-business-mac.html`
- `/id-angebote/1282-office-2021-home-and-student.html`
- `/id-angebote/1283-windows-server-2022-standard.html`
- `/id-angebote/1284-microsoft-windows-11-home-64-bit-en.html`
- `/id-angebote/1285-project-2019-standard.html`
- `/id-angebote/1286-project-2016-professional.html`
- `/id-angebote/1288-project-2016-standard.html`
- `/id-angebote/1289-project-2013-standard.html`
- `/id-angebote/1290-project-2019-professional.html`
- `/id-angebote/1292-visio-2016-professional.html`
- `/id-angebote/1293-office-2019-home-and-business.html`
- `/id-angebote/1294-office-2016-home-and-business-fuer-mac.html`
- `/id-angebote/1298-windows-7-home-premium.html`
- `/id-angebote/1299-microsoft-windows-81-professional-vollversion.html`
- `/id-angebote/1310-office-2019-home-and-business.html`
- `/id-angebote/1311-office-2019-home-and-business.html`
- `/id-angebote/1312-office-home-and-business-2013.html`
- `/id-angebote/1313-microsoft-windows-11-pro-64-bit-fr.html`
- `/id-angebote/1314-windows-server-2016-standard.html`
- `/id-angebote/1315-windows-10-home.html`
- `/id-angebote/1316-windows-10-home.html`
- `/id-angebote/1317-office-2021-home-and-student.html`
- `/id-angebote/1318-office-home-and-student-2016.html`
- `/id-angebote/1319-office-home-and-student-2016.html`
- `/id-angebote/1320-windows-11-pro.html`
- `/id-angebote/1325-office-2021-home-and-business.html`
- `/id-angebote/1326-office-2021-home-and-business.html`
- `/id-angebote/1329-windows-11-home.html`
- `/id-angebote/1331-microsoft-windows-server-2019-datacenter-en.html`
- `/id-angebote/1332-office-home-and-student-2016.html`
- `/id-angebote/1333-office-home-and-student-2016.html`
- `/id-angebote/1334-office-home-and-student-2016.html`
- `/id-angebote/1336-office-2019-home-and-business.html`
- `/id-angebote/1337-visio-2019-standard.html`
- `/id-angebote/1338-visio-2019-professional.html`
- `/id-angebote/1339-project-2019-standard.html`
- `/id-angebote/1340-project-2019-standard.html`
- `/id-angebote/1341-project-2021-standard.html`
- `/id-angebote/1342-project-2021-professional.html`
- `/id-angebote/1344-office-2016-home-and-business-fuer-mac.html`
- `/id-angebote/1345-office-home-and-business-2016.html`
- `/id-angebote/1346-office-2016-home-and-business-fuer-mac.html`
- `/id-angebote/1347-windows-10-professional.html`
- `/id-angebote/1348-project-2010-professional.html`
- `/id-angebote/1349-visio-2016-professional.html`
- `/id-angebote/1350-microsoft-visio-2013-professional-3264-bit-win.html`
- `/id-angebote/1351-microsoft-windows-server-2019-standard-multilingual.html`
- `/id-angebote/1352-microsoft-windows-10-enterprise-3264-bit.html`
- `/id-angebote/1355-office-2021-home-and-business-mac.html`
- `/id-angebote/1358-office-2021-home-and-student.html`
- `/id-angebote/1360-office-2019-home-and-student.html`
- `/id-angebote/1361-windows-10-professional.html`
- `/id-angebote/1362-office-home-and-business-2016.html`
- `/id-angebote/1363-office-home-and-student-2013.html`
- `/id-angebote/1366-access-2019.html`
- `/id-angebote/1367-windows-server-2022-datacenter.html`
- `/id-angebote/1374-office-2021-home-and-business-mac.html`
- `/id-angebote/1375-office-home-and-business-2016.html`
- `/id-angebote/1378-windows-10-professional.html`
- `/id-angebote/1379-windows-10-professional.html`
- `/id-angebote/1380-windows-10-professional.html`
- `/id-angebote/1381-windows-10-professional.html`
- `/id-angebote/1382-windows-7-professional.html`
- `/id-angebote/1383-microsoft-windows-10-pro-3264-bit-en-vollversion.html`
- `/id-angebote/1384-project-2016-professional.html`
- `/id-angebote/1385-project-2016-standard.html`
- `/id-angebote/1386-visio-2016-professional.html`
- `/id-angebote/1387-windows-10-professional.html`
- `/id-angebote/1388-windows-10-professional.html`
- `/id-angebote/1390-microsoft-office-2013-professional-3264-bit.html`
- `/id-angebote/1391-office-professional-2013.html`
- `/id-angebote/1392-office-professional-2013.html`
- `/id-angebote/1393-office-home-and-business-2013.html`
- `/id-angebote/1394-office-home-and-business-2013.html`
- `/id-angebote/1395-office-home-and-business-2013.html`
- `/id-angebote/1396-office-home-and-business-2013.html`
- `/id-angebote/1397-microsoft-windows-10-home-3264-bit-it.html`
- `/id-angebote/1398-windows-10-professional.html`
- `/id-angebote/1399-office-2019-home-and-business.html`
- `/id-angebote/1400-office-2019-home-and-student.html`
- `/id-angebote/1402-windows-10-professional.html`
- `/id-angebote/1414-project-2021-professional.html`
- `/id-angebote/1415-microsoft-visio-2021-professional-64-bit-retail-multi.html`
- `/id-angebote/1416-visio-2021-standard.html`
- `/id-angebote/1417-sql-server-2019-standard.html`
- `/id-angebote/1433-sql-server-2016-standard.html`
- `/id-angebote/1434-sql-server-2017-standard.html`
- `/id-angebote/1435-windows-server-2019-rds-user-cal.html`
- `/id-angebote/1436-office-2021-professional.html`
- `/id-angebote/1437-office-2019-home-and-student.html`
- `/id-angebote/1438-office-professional-2010.html`
- `/id-angebote/1439-office-professional-2010.html`
- `/id-angebote/1440-visio-2016-standard.html`
- `/id-angebote/1441-project-2013-professional.html`
- `/id-angebote/1442-windows-10-enterprise-ltsc-2019.html`
- `/id-angebote/1447-microsoft-windows-server-2016-essentials-64-bit-vollversion.html`
- `/id-angebote/1460-microsoft-windows-server-2022-standard-vollversion-en.html`
- `/id-angebote/1462-microsoft-windows-11-pro-de.html`
- `/id-angebote/1463-microsoft-windows-server-2022-standard-en.html`
- `/id-angebote/1464-windows-server-2022-user-cal.html`
- `/id-angebote/1465-microsoft-project-2021-professional-vollversion-multi.html`
- `/id-angebote/1466-microsoft-sql-server-2019-standard-vollversion-esd.html`
- `/id-angebote/1468-microsoft-visio-2021-professional-retail-vollversion.html`
- `/id-angebote/1473-microsoft-windows-11-pro-vollversion.html`
- `/id-angebote/1474-microsoft-windows-server-2022-user-cal-1-50.html`
- `/id-angebote/1475-copy-of-microsoft-word-2019.html`
- `/id-angebote/1476-microsoft-windows-server-2019-datacenter-de.html`
- `/id-angebote/1477-microsoft-powerpoint-2019-multi-esd.html`
- `/id-angebote/1478-microsoft-excel-2019-multi-esd.html`
- `/id-angebote/1480-microsoft-windows-11-enterprise-64-bit-vollversion.html`
- `/id-angebote/1482-microsoft-windows-11-pro-de-64-bit-esd.html`
- `/id-angebote/1483-microsoft-windows-10-pro-3264-bit-multi-esd-vollversion.html`
- `/id-angebote/1484-microsoft-windows-server-2022-device-cal.html`
- `/id-angebote/1485-microsoft-windows-server-2016-rds-user-cal.html`
- `/id-angebote/1486-microsoft-windows-server-2016-user-cal.html`
- `/id-angebote/1487-microsoft-windows-server-2022-standard-1624-core-esd.html`
- `/id-angebote/1488-microsoft-office-2010-home-and-business-vollversion.html`
- `/id-angebote/1489-microsoft-windows-server-2019-user-cal.html`
- `/id-angebote/1490-microsoft-windows-7-professional-vollversion-de-3264-bit-esd.html`
- `/id-angebote/1491-microsoft-outlook-2010-vollversion.html`
- `/id-angebote/1492-microsoft-windows-11-pro-64-bit-nl.html`
- `/id-angebote/1493-microsoft-windows-10-professional-3264-bit-es.html`
- `/id-angebote/1494-microsoft-windows-10-home-3264-bit-de.html`
- `/id-angebote/1495-microsoft-windows-10-home-3264-bit-de.html`
- `/id-angebote/1496-microsoft-windows-10-home-3264-bit-nl.html`
- `/id-angebote/1497-microsoft-windows-10-home-3264-bit-vollversion-de.html`
- `/id-angebote/1498-microsoft-windows-10-home-3264-bit-vollversion-en.html`
- `/id-angebote/1499-microsoft-windows-10-home-3264-bit-es.html`
- `/id-angebote/1503-microsoft-windows-server-2016-standard-de-esd.html`
- `/id-angebote/1504-norton-360-standard-esd.html`
- `/id-angebote/1506-microsoft-windows-11-professional.html`
- `/id-angebote/1512-microsoft-windows-server-2019-standard-vollversion-de.html`
- `/id-angebote/1514-microsoft-windows-server-2019-device-cal.html`
- `/id-angebote/1515-microsoft-windows-server-2022-device-cal-esd.html`
- `/id-angebote/1524-microsoft-sql-server-2012-standard-vollversion.html`
- `/id-angebote/1525-microsoft-office-2010-home-and-student-vollversion.html`
- `/id-angebote/1527-microsoft-windows-10-pro-for-workstation-vollversion.html`
- `/id-angebote/1579-microsoft-windows-11-pro-64-bit-es.html`
- `/id-angebote/1601-windows-server-2025-standard-vollversion.html`
- `/id-angebote/1670-microsoft-office-2024-home-and-business-accountgebunden-fuer-winmac-en.html`
- `/id-angebote/1671-microsoft-office-2024-home-and-business-accountgebunden-fuer-winmac-fr.html`
- `/id-angebote/1672-microsoft-office-365-single-personal-de-esd.html`
- `/id-angebote/1674-microsoft-windows-server-2022-essentials-esd-vollversion.html`
- `/id-angebote/1675-microsoft-windows-server-2025-essentials-esd-vollversion.html`
- `/id-angebote/1676-microsoft-windows-server-2025-datacenter-vollversion.html`
- `/id-angebote/1677-microsoft-office-365-single-personal-esd.html`
- `/id-angebote/1679-kopie-von-windows-server-2025-standard-vollversion.html`
- `/windows-11/1673-microsoft-windows-11-pro-for-workstation-esd-vollversion.html`
