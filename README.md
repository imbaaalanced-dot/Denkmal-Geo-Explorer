# Denkmal Geo Explorer v0.2

Mobile-first Forschungsatlas für Kirchende/Westende in Herdecke. Eigenständiges Projekt, nicht Denkmal TD.

## Start
Öffne index.html im Browser (erstmalig Internet für WMS nötig) oder die GitHub-Pages-Seite, sobald Pages erfolgreich veröffentlicht ist. Kein Build, keine Bibliothek, keine Anmeldung. Karten lassen sich verschieben, zoomen, überblenden; eigene ungeprüfte Fundstellen können lokal gespeichert und exportiert werden. Bereits abgerufene WMS-Kartenbilder werden über einen Service-Worker-Cache (sw.js) lokal gehalten und stehen danach offline zur Verfügung.

## Gebiet
ETRS89 / UTM32N (EPSG:25832), Mittelpunkt 390349 / 5697604, gerundet aus 51.419028 N, 7.423056 E; BBOX 389349,5696604,391349,5698604. Kirche: https://www.kirchen-galerie.de/de/?m=kirche&p=14370

## Quellenkatalog
| Produkt | Zugang | Status |
|---|---|---|
| Uraufnahme 1836–1850 | https://www.wms.nrw.de/geobasis/wms_nw_uraufnahme | Dokumentierter Layer nw_uraufnahme_rw, Live-Test offen |
| DOP10 RGB/CIR/NIR | https://www.wms.nrw.de/geobasis/wms_nw_dop | Layer nw_dop_rgb, nw_dop_cir, nw_dop_nir gegen GetCapabilities 1.3.0 verifiziert (10 cm/Pixel); wms_nw_dop20 eingestellt, DOP10 löst DOP20 ab |
| Schummerung NW/NO (25 cm) | https://www.wms.nrw.de/geobasis/wms_nw_dgm-schummerung | Layer nw_dgm-schummerung_pan/_col (NW) und _pan_ne/_col_ne (NO) gegen GetCapabilities 1.3.0 verifiziert; 0,25 m/Pixel |
| DGM1 GeoTIFF | https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/dgm1_tiff/ | Kacheln und Abdeckung noch prüfen |
| LAZ | https://www.opengeodata.nrw.de/produkte/geobasis/hm/3dm_l_las/3dm_l_las/ | Kacheln und Abdeckung noch prüfen |

Nachweise: [GovData Uraufnahme](https://www.govdata.de/suche/daten/preussische-kartenaufnahme-nw-1-25-000-uraufnahme-1836-1850), [Layerkatalog Uraufnahme](https://directory.spatineo.com/service/11581/), [map.nrw DOP](https://map.nrw/dokumentation/latest/), [Schummerung](https://directory.spatineo.com/service/17707/), [GovData LAZ](https://data.gov.de/suche/daten/3d-messdaten-nw775a5). Datenlizenz Deutschland – Zero 2.0 ist für Uraufnahme und Schummerung dokumentiert; produktbezogene Lizenzbedingungen vor Weiterverteilung prüfen. Kartenquellen: Geobasis NRW. WMS-Ausgabepixel sind nicht gleich native Auflösung.

## Roadmap
- v0.1: interaktiver WMS-Vergleich, UTM, lokale Notizen.
- v0.2: DOP10 RGB/CIR/NIR und 25-cm-Schummerung (Grau/Farbe, NW/NO) verifiziert, Modus "native Auflösung", Offline-Cache der WMS-Kartenbilder via Service Worker. Erledigt.
- v0.3: DGM1-Mosaik, Höhenprofile, Reliefanalyse.
- v0.4: 3D mit LOD, LAZ-Auswertung; Android 4 GB RAM als Ziel.
- v0.5: historischer Forschungsatlas mit Quellen und Unsicherheitsstufen, Erweiterung bis Gedern.

Keine historische Fundstelle wird allein durch Geländeform als bestätigt eingestuft. Kein GPS-Zugriff, kein Account, keine Übermittlung der lokal gespeicherten Notizen.

## Veröffentlichung
GitHub Pages über GitHub Actions (Settings → Pages → Source: GitHub Actions). Workflow und Live-Dienstprüfung sind separat vom Quellcode-Commit zu verifizieren.
