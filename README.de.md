[English](./README.md) · [Русский](./README.ru.md) · [Español](./README.es.md) · [简体中文](./README.zh-CN.md) · [Português (Brasil)](./README.pt-BR.md) · **Deutsch**

![MotionKit — Bewegungserfassung aus Videos](./motionkit-cover.jpg)

# MotionKit 0.1.0

Erstelle auf deinem Windows-PC eine 3D-Animation aus einem kurzen Video mit einer Person. Wähle einen Ausschnitt und ein Profil für die Kontaktkorrektur. Du erhältst FBX- und BVH-Dateien, Gelenkkoordinaten und ein synchronisiertes Video zur Bewegungskontrolle.

**Windows x64 · NVIDIA-Grafikkarte · RGB MoCap + GEM-X · 30 Bilder pro Sekunde**

MotionKit steuert die Verarbeitung, wendet das gewählte Profil an, startet den Export und prüft die Dauer. Zusätzlich zeigt es zwei Ansichten des Skeletts neben dem Originalvideo. [RGB MoCap von toyxyz](https://github.com/toyxyz/toyxyz_RGBMocap) und GEM-X ermitteln die Körperhaltungen, korrigieren die Kontakte und exportieren die Skelettanimation.

Die Verarbeitung läuft lokal. RGB MoCap und die Modelldateien installierst du separat. Das Repository enthält keine Videoaufnahmen, Modellgewichte oder fertigen Animationen.

## Schnellstart

Wenn RGB MoCap und GEM-X bereits eingerichtet sind, kannst du mit Schritt 3 beginnen. Die Benutzeroberfläche ist auf Russisch. In der Anleitung steht die deutsche Bedeutung jeweils neben der russischen Beschriftung. Du kannst MotionKit auch [über PowerShell starten](#start-mit-powershell).

1. Installiere die Windows-Version von RGB MoCap in einem Ordner mit kurzem Pfad und Schreibzugriff. Führe `install.cmd` aus. Schließe RGB MoCap, bevor du `Setup_GEMX.cmd` startest. Beachte die Nutzungsbedingungen der einzelnen Anbieter.
2. Starte `RGBMoCap.cmd` und wähle **GEM-X → Model Manager → Download All**. Warte, bis alle Downloads abgeschlossen sind, und prüfe die Einrichtung mit **Help → Check System**. Für die Installation und den Download der Modelle brauchst du eine Internetverbindung. Weitere Hinweise findest du in der [Anleitung zu GEM-X](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/docs/models/GEMX.md).
3. Lege den Ordner `MotionKit` neben dem Ordner `RGBMoCap` oder `toyxyz_RGBMocap` ab. Starte `Start.cmd`. Wenn das Programm nach dem Speicherort fragt, wähle die Datei `RGBMoCap.cmd` deiner Installation. Alternativ kannst du die Umgebungsvariable `RGBMOCAP_HOME` auf den Ordner setzen, der diese Datei enthält. MotionKit verwendet die mit RGB MoCap gelieferte Python-Laufzeitumgebung.
4. Klicke auf **Проверить установку** (Installation prüfen). Wähle unter **Видео** (Video) die Datei und unter **Куда сохранить** (Speicherort) den Ausgabeordner. Gib **Начало, с** (Start) und **Конец, с** (Ende) in Sekunden an. Lässt du das Endfeld leer, läuft die Verarbeitung bis zum letzten Bild. Für den ersten Test eignet sich eine 2 bis 5 Sekunden lange Aufnahme ohne Schnitt, bei der die Kamera stillsteht und Hände und Füße sichtbar sind.
5. Wähle unter **Движение** (Bewegung) ein Profil und unter **Экспорт** (Export) ein Zielskelett. Aktiviere **Добавить меш манекена в FBX**, um das Mesh der Figur einzubetten. Klicke auf **Обработать видео** (Video verarbeiten) und anschließend auf **Открыть результат** (Ergebnisse öffnen). Prüfe `export/review.mp4`, bevor du die FBX-Datei in deinen Editor importierst.

## Profile für die Kontaktkorrektur

| Profil | Bedienoberfläche | Wert für `--preset` | Glättung | Kontakte |
| --- | --- | --- | --- | --- |
| Gehen | Ходьба | `ground` | Normal | Beide Füße auf einer Ebene |
| Parkour | Паркур | `parkour` | Leicht | Füße und Handflächen auf unterschiedlichen Höhen |
| Abrollen | Перекаты | `floorwork` | Leicht | Füße, Handflächen und Körper auf einer Ebene |
| Ohne Korrektur | Без коррекции | `raw` | Aus | Ursprüngliche Bewegung aus GEM-X |

Pro Durchlauf verarbeitet MotionKit eine durchgehende Aufnahme mit 4 bis 1.800 Bildern und einer Länge von höchstens 60 Sekunden. Grenze bei längeren Videos den Zeitraum ein. Teile geschnittenes Material an den Schnittstellen in separate Aufnahmen auf.

Vergleiche die korrigierte Bewegung mit den Rohdaten, wenn die Füße rutschen, die Person sich schnell dreht oder Gliedmaßen verdeckt sind. Die Kontaktpositionen sind Schätzwerte. Passe die Bewegung an die tatsächliche Geometrie der Hindernisse an, ergänze verdeckte Posen und arbeite komplexe Tricks von Hand nach.

## Ausgabedateien

Jeder Durchlauf legt einen eigenen Ordner `take_…` an. Frühere Aufnahmen bleiben erhalten.

| Datei | Inhalt |
| --- | --- |
| `export/soma.fbx`, `export/soma.bvh` | Animation des SOMA-Skeletts. Die BVH-Datei ist mit dem Profil Generic / Blender kompatibel. Die FBX-Datei kann Hilfsknochen enthalten. |
| `export/manny.fbx` oder `export/quinn.fbx` | Animation des gewählten UE5-Mannequins, auf Wunsch mit Mesh. Für das UEFN-Skelett ist ein separates Retargeting erforderlich. |
| `export/review.mp4` | Stummes Video mit XY- und ZY-Ansicht der SOMA-Pose vor der Übertragung auf das Mannequin. In beiden Ansichten bleibt das Becken horizontal zentriert. Türkis markiert die linke Körperseite der gefilmten Person, Orange die rechte. |
| `export/joints.csv` | Bildnummer ab null, Zeit in Sekunden und Weltkoordinaten von 77 SOMA-Gelenken in Zentimetern mit der Y-Achse nach oben. Die Positionen werden vor der Verschiebung zum Koordinatenursprung beim Export erfasst. |
| `export/solver.json` | Bericht der Kontaktberechnung bei aktivierter Korrektur. |
| `report.json` | Einstellungen, Bildanzahl, Dateigrößen und SHA-256-Prüfsummen. |
| `capture/`, `process.log` | Lokales RGB-MoCap-Projekt und Diagnoseprotokoll. Bewahre beides für spätere Änderungen auf. |

**Nimm die Ordner der einzelnen Aufnahmen nicht in die Versionsverwaltung auf.** Sie enthalten Originalbilder und lokale Dateipfade.

Öffne zum Bearbeiten der Kontakte `capture/project.json` in RGB MoCap. Prüfe die Kontaktphasen der Hände und Füße, wende die Korrektur an und exportiere die Animation erneut aus RGB MoCap. Für die manuelle Bearbeitung in Cascadeur kannst du das Mannequin mit Mesh exportieren und ein separates Steuerungsrig erstellen.

## Start mit PowerShell

Führe die folgenden Befehle im Ordner MotionKit aus. Das Beispiel setzt voraus, dass der Ordner `RGBMoCap` direkt daneben liegt. Die Befehle prüfen die Installation und verarbeiten die Sekunden 1 bis 4 aus `clip.mp4` mit dem Parkour-Profil und dem Manny-Skelett.

```powershell
$env:RGBMOCAP_HOME = (Resolve-Path '..\RGBMoCap').Path
$python = Join-Path $env:RGBMOCAP_HOME 'runtime\python.exe'
& $python -I -B -X utf8 .\motionkit.py --check
& $python -I -B -X utf8 .\motionkit.py .\clip.mp4 --start 1 --end 4 --preset parkour --target manny --out .\output
```

| Option | Werte oder Funktion |
| --- | --- |
| `--preset` | `ground`, `parkour`, `floorwork` oder `raw` |
| `--target` | `soma`, `manny` oder `quinn` |
| `--mesh` | Exportiert das Mesh des Mannequins mit |
| `--rgb` | Gibt den Installationspfad von RGB MoCap an |

Der Rückgabewert 0 bedeutet, dass die Verarbeitung erfolgreich war. Bei Fehlern findest du weitere Informationen in `process.log` im jeweiligen Ausgabeordner. Falls das Programm nicht startet, prüfe, ob die Windows-Installation von RGB MoCap die Dateien `runtime/python.exe` und `cli_boot.py` enthält.

## Speicherplatz und Kompatibilität

Auf einem Windows-Testrechner mit einer RTX 3080 belegten RGB MoCap und das GEM-X-Modell rund 23,6 GB. Dateien mit mehreren Hardlinks wurden nur einmal gezählt. Download-Cache und Videos blieben unberücksichtigt. Plane für eine Neuinstallation 45 bis 50 GB freien Speicherplatz ein. Der tatsächliche Bedarf hängt von den Versionen und dem Dateisystem ab.

Ein drei Sekunden langer Testclip mit Kontaktkorrektur erzeugte einschließlich der Exporte rund 45 MB an Arbeitsdaten. Plane für längere Aufnahmen zusätzlichen Speicherplatz ein.

Getestet wurden zwei lokale Durchläufe mit 90 und 30 Bildern sowie der erneute Import der FBX-Dateien in Blender 4.5. Zum Einsatz kam die Windows-Version von RGB MoCap mit dem Manifest vom 2026-11-25. Änderungen an der Kommandozeilenschnittstelle oder am SOMA-Cacheformat können Anpassungen an MotionKit erfordern.

MotionKit läuft ohne Unreal Editor, Houdini, Kimodo, MotionBricks oder Cascadeur.
