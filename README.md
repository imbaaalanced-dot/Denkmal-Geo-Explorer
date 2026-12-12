# Denkmal Geo Explorer v1.0

Mobile-first Forschungsatlas für Kirchende/Westende in Herdecke. Eigenständiges Projekt, nicht Denkmal TD.

## Start
Öffne index.html im Browser (Internet für WMS nötig) oder die GitHub-Pages-Seite, sobald Pages erfolgreich veröffentlicht ist. Kein Build, keine Bibliothek, keine Anmeldung. Karten lassen sich verschieben, zoomen, überblenden; eigene ungeprüfte Fundstellen können lokal gespeichert und exportiert werden.

## Gebiet
ETRS89 / UTM32N (EPSG:25832), Mittelpunkt 390349 / 5697604, gerundet aus 51.419028 N, 7.423056 E; BBOX 389349,5696604,391349,5698604. Kirche: https://www.kirchen-galerie.de/de/?m=kirche&p=14370

## Quellenkatalog
| Produkt | Zugang | Status |
|---|---|---|
| Uraufnahme 1836–1850 | https://www.wms.nrw.de/geobasis/wms_nw_uraufnahme | Dokumentierter Layer nw_uraufnahme_rw, WMS-Abruf bestätigt am 12.12.2026 |
| DOP | https://www.wms.nrw.de/geobasis/wms_nw_dop | Dokumentierter Layer nw_dop_rgb, WMS-Abruf bestätigt; lokale native Auflösung offen |
| Schummerung NW/NO | https://www.wms.nrw.de/geobasis/wms_nw_dgm-schummerung | Dokumentierte Layer nw_dgm-schummerung_pan und nw_dgm-schummerung_pan_ne, Live-Test offen |
| DGM1 GeoTIFF | https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/dgm1_tiff/ | Vier 1-m-GeoTIFFs validiert über WCS am 12.12.2026; siehe Actions-Artefakt |
| LAZ | https://www.opengeodata.nrw.de/produkte/geobasis/hm/3dm_l_las/3dm_l_las/ | Kacheln und Abdeckung noch prüfen |

Nachweise: [GovData Uraufnahme](https://www.govdata.de/suche/daten/preussische-kartenaufnahme-nw-1-25-000-uraufnahme-1836-1850), [Layerkatalog Uraufnahme](https://directory.spatineo.com/service/11581/), [map.nrw DOP](https://map.nrw/dokumentation/latest/), [Schummerung](https://directory.spatineo.com/service/17707/), [GovData LAZ](https://data.gov.de/suche/daten/3d-messdaten-nw775a5). Datenlizenz Deutschland – Zero 2.0 ist für Uraufnahme und Schummerung dokumentiert; produktbezogene Lizenzbedingungen vor Weiterverteilung prüfen. Kartenquellen: Geobasis NRW. WMS-Ausgabepixel sind nicht gleich native Auflösung.

## Roadmap
- v0.1: interaktiver WMS-Vergleich, UTM, lokale Notizen.
- v0.2: verifizierte Raster-Kacheln, Offline-Paket, DOP10/20 und 25-cm-Schummerung.
- v0.3: DGM1-Mosaik, Höhenprofile, Reliefanalyse.
- v0.4: 3D mit LOD, LAZ-Auswertung; Android 4 GB RAM als Ziel.
- v0.5: historischer Forschungsatlas mit Quellen und Unsicherheitsstufen, Erweiterung bis Gedern.

Keine historische Fundstelle wird allein durch Geländeform als bestätigt eingestuft. Kein GPS-Zugriff, kein Account, keine Übermittlung der lokal gespeicherten Notizen.

## Veröffentlichung
GitHub Pages über GitHub Actions (Settings → Pages → Source: GitHub Actions). Workflow und Live-Dienstprüfung sind separat vom Quellcode-Commit zu verifizieren.

## v0.2 Kartenlabor
Wischvergleich, Strecken- und Polygonflächenmessung in UTM, Kategorien, Quellenstatus, Bearbeitung und JSON-Import/Export. Service Worker speichert maximal 12 besuchte WMS-Bilder; kein vollständiger Offline-Atlas. Die DGM1-Pipeline hat vier Kacheln erfolgreich validiert ([Artefakt](https://github.com/imbaaalanced-dot/Denkmal-Geo-Explorer/actions/runs/48909853187/artifacts/16588406711)). Gemeldete Höhenextreme 112.98–255.51 m. Noch keine Höhenprofile in der Browseransicht. Tests: `node --test tests/atlas.test.cjs`. Geodatenquelle: https://www.wcs.nrw.de/geobasis/wcs_nw_dgm.

## v0.3 Geländelabor
- DGM1: 2.000 × 2.000 Rasterzellen, 1 m Pixel, uint16 little-endian mit Höhenoffset und 0,01 m Quantisierung (keine Aussage zur absoluten Messgenauigkeit), SHA-256-Prüfung.
- Höhenfarben, Hangneigung aus zentralen Differenzen, gerasterte 5-m-Höhenlinien als Vergleichsebene.
- Höhenabfrage, frei gezeichnete Höhenprofile, Stichprobenabstand etwa 5 m, Auf-/Abstieg, maximales Stichprobengefälle und CSV-Export.
- Der Pages-Build übernimmt die validierten vier GeoTIFFs, prüft deren Hashes, Georeferenzierung und Abdeckung. Bei abgelaufenem Artefakt erneuter WCS-Abruf. Keine unbestätigten historischen Fundstellen.
- Offline-App-Shell und begrenzte WMS-Zwischenspeicherung; das DGM1 benötigt aktuell Netzwerk beim Laden. Kein vollständiger Offline-Atlas. Keine automatische Wegsuche; Höhenwerte bilden das Gelände ohne Gebäude und Vegetation ab.
- Tests: `node --test tests/*.test.cjs`.


## v0.4 Archäologisches Relief
- Gaussian residual (vereinfachtes lokales Reliefmodell, nicht das vollständige LRM-Verfahren): sigma 5 und 15 m; negative Abweichungen blau, positive braun; Anzeigebereiche ±1/±2 m.
- Mehrdirektionale Schummerung: RMS aus acht Beleuchtungsrichtungen, Sonnenhöhe 35°.
- Approximierter Sky View Factor: 16 Richtungen, neun Abstände 1–30 m. Fehlende Randnachbarschaft maskiert; keine Extrapolation.
- Forschungsansichten Hohlwege, Pingen, Steinbrüche, historische Wege. Geländeform allein belegt keine historische Nutzung.
- Zoom bis 62,5 m Kartenbreite; Luftbild-Detailmodus fordert bis 2048 px bzw. 0,1 m Ausgabepixel an. Separate WMS-Pipeline erstellt 16 georeferenzierte 500-m-Kacheln mit 0,2 m Ausgabepixeln. Native örtliche DOP10/20-Quellauflösung und Bildflugdatum bleiben ungeprüft. Keine vollständige Offline-Integration der Kacheln.
- Reliefprodukte werden aus amtlichen DGM1-Werten reproduzierbar gebaut; Metadaten, Hashes und synthetische Tests im Pages-Build. Geobasis NRW als Quelle.


## v0.5 3D-Geländelabor
WebGL-Ansicht mit 65², 129² oder 193² Geländestützpunkten (max. 73.728 Dreiecke), Zoom, Orbit, Ausschnittwechsel, dynamischer Beleuchtung, Höhenüberhöhung, historischer Überblendung und sechs weiteren Texturen. DGM1 bleibt 1 m; Mesh-Auflösung hängt vom Ausschnitt ab. Bei 500 m oder kleiner werden höchstens vier der verifizierten 20-cm-Ausgabekacheln verwendet, jeweils in eine 1024²-Textur zusammengesetzt. Größere Ansichten verwenden ein 2048²-Mosaik. Historische Textur ist das 1000²-WMS-Bild, nicht die ursprüngliche historische Landschaft. Keine Gebäude- oder Vegetationsmodelle, kein LAZ, kein vollständiger Offline-Atlas. Browser-/GPU-Praxistest erforderlich. Keine externe Bibliothek oder Anmeldung.


## v0.6 – Regionalatlas Ende
60 km² (10 × 6 km), EPSG:25832 BBOX 384000,5694000,394000,5700000. Kirchende, Westende, Ostende, Gedern (auch Witten), Ahlenberg. Rechteckiger Forschungsrahmen, keine historische Grenze. Regionale WMS-Karten, Zoom, Vergleich, Ortsnavigation, separate lokale Fundstellen, Profil und CSV. DGM-Übersicht 5 m als Mittel aus 1-m-WCS-Zellen (15 2-km-Blöcke, Fallback 1-km-Teilblöcke); Build prüft CRS, Bounds, Raster, Abdeckung, Hashes. Bei Datenabruf-Fehler bleibt der WMS-Atlas verfügbar. Pilotgebiet und 3D bleiben unverändert. LAZ und regionaler 1-m-3D-Atlas folgen separat. Ortskoordinaten: https://mapcarta.com/de/18189924 ; https://mapcarta.com/de/18059236 ; https://mapcarta.com/de/17966750 ; https://www.british1.co.uk/maps/germany/nordrhein-westfalen/ennepe-ruhr-kreis/Ahlenberg-Ennepe-Ruhr-Kreis-Germany-map.html .


## v0.7 Regionales 3D-Geländelabor
10 × 6 km rechteckige WebGL-Gesamtansicht; maßstäbliche Rechteckgeometrie, Ortsnavigation, historische Textur und Luftbild. 5-m-Übersicht, 60 separate 1-km²-DGM1-Dateien mit Hashprüfung; Ausschnitte ≤ 1 km laden höchstens vier Detailkacheln, Cache maximal sechs. 15 regionale 2-km-Luftbildkacheln mit 1-m-Ausgabepixeln; historische Übersicht 5 m Ausgabe. Pilotgebiet bleibt separat mit 20-cm-Ausgabepixeln und Reliefanalyse. Browser-Mesh 65²–193² Stützpunkte, keine garantierte native 1-m-Meshauflösung. LAZ-Katalog: 60 amtlich gelistete Dateien, LAS-Header/Punktdaten offen. Kein vollständiger Offline-Atlas. Browserprüfungen in CI; echter Android-GPU-Test offen.


## v0.8 LiDAR- und Bergbauforschungslabor
Drei ausgewählte amtlich gelistete LAZ-Kacheln (Kirchende, Gedern, Westende); tatsächliche LAS-Punktströme werden vollständig gezählt und nach Originalklassen aufgeschlüsselt. Georeferenzierung über LAS-Header oder ausdrücklich nur Ausdehnungsprüfung bei fehlendem CRS. Maximal 120.000 tatsächlich gemessene Punkte je Browserstichprobe, systematisch ausgedünnt; Originaldatei verlinkt, kein vollständiger LAZ-Viewer. WebGL mit Klassenfilter, Höhenfärbung, Drehung und Zoom. Regionale 5-m-Reliefübersicht (Sigma 25/75 m), Mehrfachschummerung; 60 1-m-Reliefkacheln je Maßstab 5/15 m Sigma mit 64-m-Nachbarhalo. Detailrelief bis 1,25 km Kartenbreite. Befunde sind Hypothesen, keine automatisch identifizierten Bergbaustellen. Quelle Geobasis NRW, LAZ-Lizenz https://www.geoportal.de/info/ef0b51eb-31ea-49dd-a1c3-42e565c2b1a1 .


## v0.9 Historischer Quellenatlas
12 redaktionelle Starteinträge, davon drei belegte Referenzpunkte (Dorfkirche, Haus Kallenberg, Haus Ende); übrige Einträge bewusst ohne Punkt. Historische Quellenhinweise, Lageunsicherheit und Forschungshypothesen getrennt; Archivlaufzeiten nicht als Betriebsjahre auslegen. Quellenregister, Filter, lokale private Beobachtungen (JSON-Import/-Export), WGS84-GeoJSON der lokalisierten Referenzen, 2D-/3D-Links. Quellenprüfung: einzelne Webangebote nur über indexierte Textausschnitte erreichbar; Archivfindmittel textlich zugänglich, PDF-Seitenbild nicht abrufbar. Kein vollständiges Bergbaukataster, keine neu verifizierten Grubenrisse, keine automatische Fundstellenerkennung.


## v1.0 – gemeinsames Forschungsportal
Startseite: home.html (bisherige index.html bleibt als Detailatlas kompatibel). Installierbare PWA mit Manifest und PNG-Icons; Installation hängt vom Browser ab. Offline-Pakete für Regionalübersicht, Pilotgebiet, LiDAR-Stichproben und 15 wählbare Detailblöcke; Größen und SHA-256 werden aus den tatsächlichen Build-Dateien erzeugt. Download wird erst nach vollständiger Prüfung als gespeichert markiert. Regionalpaket enthält 5-m-DGM, Luftbilder, historische Karte und Regionalrelief. Zusätzliche Detailblöcke liefern je vier DGM1- und je zwei Reliefmaßstäbe. Nachbarblöcke können an Kachelgrenzen erforderlich sein. Regionales NW/NO-Live-WMS benötigt Internet; lokal verfügbare Mehrfachschummerung bleibt auswählbar. Kein Voll-Offline-Zugriff auf externe Archive oder Original-LAZ-Dateien. Lokale Forschungsregister bleiben erhalten; Gesamtsicherung als JSON. Browserdaten können gelöscht werden. Neuer CI-Test schaltet die Netzwerkverbindung im Browser nach Paketdownload ab und prüft 2D/3D/Quellenatlas. Physischer Android-Test und tatsächliche Installationsprüfung offen.
