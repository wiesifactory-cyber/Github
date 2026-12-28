# Analyse der neuen Shop-Vorschau

Stand 28.12.2026. Grundlage sind Code, gespeicherte Seiten und Bildschirmfotos aus dem Paket `shop-vorschau-analyse`. Am Shop wurde nichts geändert und nichts bestellt.

**Kurz gesagt:** Aufbau und Kaufweg stehen. Vor dem Livegang müssen fünf Dinge erledigt sein (ganz unten). Am wichtigsten: Der Vorschau-Schalter darf nicht einfach für alle eingeschaltet werden, und die erfundene Kaufmeldung muss weg.

**So habe ich geprüft:** Code gelesen, Bildschirmfotos angesehen und die gespeicherten Seiten in Chromium geöffnet, vor allem in Handygröße (390 px). Anfragen, die etwas an den Shop senden, waren gesperrt.

- **Belegt** = im Code gesehen oder im Test nachgestellt.
- **Vermutung** = plausibel, aber nicht getestet.
- Aufwand: **klein** = unter 1 Stunde, **mittel** = einige Stunden, **groß** = 1 Tag oder mehr (grobe Schätzung).
- Dateien ohne Ordner: `startseite.html` liegt in `code/start-und-shopseite/`, `skripte.html`, `kopf.html`, `stil.css` und `geruest…` in `code/snippet-61/`, nummerierte Seiten in `seiten/`.

## A. Muss vor dem Livegang weg oder geändert werden

### 1. Vorschau-Schalter nicht einfach für alle einschalten (Belegt, am aktuellen Snippet prüfen)
- **Problem:** Wenn die Vorschau an ist, sagt der Shop Google „nicht aufnehmen“ und schaltet Zwischenspeicher und WP-Rocket-Optimierung ab. Stelle: `geruest-stand-27-12.php:44-49`. Wird für den Livegang nur `wfn_an()` auf „immer an“ gestellt, gilt das für alle Kunden.
- **Was der Kunde merkt:** langsamere Seiten. Der Shop kann aus der Google-Suche fallen.
- **Lösung:** eigenen Live-Zustand bauen: Design an, aber ohne `noindex`, ohne Cache-Sperre und ohne Hinweis „Vorschau des neuen Shops“ (Zeile 97). Danach WP Rocket leeren und die Antwort-Kopfzeilen prüfen.
- **Aufwand:** klein bis mittel

### 2. Erfundene Kaufmeldung „Jemand aus Linz kaufte …“ (Belegt)
- **Problem:** Das Fenster ist fest eingebaut und zeigt keinen echten Kauf. Stellen: `startseite.html:397` und `:453`, Foto `01-startseite-handy.jpg`. Es trägt noch den Zusatz „Beispiel für den Entwurf“.
- **Was der Kunde merkt:** Eine erfundene Meldung kostet Vertrauen. Sie kann außerdem als irreführende Werbung abgemahnt werden. Am Handy verdeckt sie die Full-Custom-Kachel.
- **Lösung:** Block und Auslöser löschen.
- **Aufwand:** klein

### 3. Menüpunkt „Universal“ führt ins Leere (Belegt)
- **Problem:** Unter Plastics steht „Universal“ (`skripte.html:6`, `startseite.html:405`). Ohne Anmeldung liefert die Adresse am 28.12. einen 404-Fehler. Die Kategorie ist laut `CLAUDE.md` für Kunden versteckt.
- **Was der Kunde merkt:** Fehlerseite direkt aus dem Hauptmenü.
- **Lösung:** Eintrag samt Bild aus allen drei Menü-Listen nehmen (auch `shopseite.html`) oder die Kategorie freigeben.
- **Aufwand:** klein

### 4. Zahlungsarten stehen überall anders (Belegt)
- **Problem:** Startseite: „Mit Karte oder PayPal“ (`startseite.html:380`). Versandseite und AGB 3.5: zusätzlich Klarna, Apple Pay, Google Pay, aber kein EPS. Kasse: auch EPS (`11-kasse.html:4117`).
- **Was der Kunde merkt:** Wer Klarna oder EPS sucht, sieht es erst in der Kasse.
- **Lösung:** Startseite und Versandseite an die Kasse angleichen. Die AGB habe ich nicht angefasst, das entscheidest du.
- **Aufwand:** klein

### 5. Aussagen, die du belegen können musst (nicht prüfbar)
- „Über 3000 Fahrer vertrauen uns“ und „5,0 / 43 Bewertungen“ (`startseite.html:316`) sind fest eingetragen. Die 43 veralten mit jeder neuen Bewertung.
- **Lösung:** Zahl 3000 aus den Bestellungen belegen. Bei den Sternen den Stand dazuschreiben oder regelmäßig nachziehen.
- **Aufwand:** klein

## B. Kaufweg am Handy

### 6. Das auf der Startseite gewählte Bike geht verloren (Belegt, wichtigster Punkt für den Verkauf)
- **Problem:** Der Kunde wählt Marke, Modell und Baujahr. Weitergegeben wird höchstens die Marke (`startseite.html:425`):
  - Die 8 Dekor-Karten darunter führen ohne Bike zum Produkt.
  - Ändert der Kunde nur Modell oder Jahr und lässt Derbi stehen, wird gar nichts weitergegeben (`s.gew` wird nur in Zeile 429 gesetzt).
- **Was der Kunde merkt:** Er wählt sein Bike auf der Startseite und muss es auf der Produktseite noch einmal wählen.
- **Lösung:** Die Produktseite kann ein gemerktes Bike schon übernehmen (`05-produkt-buddy.html:4621`, Speicher `wfBike`). Im Test hat das mit der Marke Rieju geklappt. Die Startseite muss dort nur Marke, Modell und Jahr ablegen. Dafür müssen die Modellnamen gleich heißen: Startseite „MRT 50“ und „MRT 125“, Bike-Seite „MRT 50-125“.
- **Aufwand:** mittel

### 7. Fehlermeldungen kommen in der falschen Reihenfolge (Belegt, älteres Formular-Snippet)
- **Problem:** Tippt man bei Buddy sofort unten auf „In den Warenkorb“, springt die Seite weit nach unten zur Frage nach Nachbau-Plastik. Erst nach dieser Antwort springt sie wieder nach oben zu „Bitte wähle deine Marke“.
- **Was der Kunde merkt:** Er wird hin- und hergeschickt.
- **Lösung:** zuerst das Bike prüfen, dann die Schritte darunter.
- **Aufwand:** klein bis mittel

### 8. Häkchen bei Schritten, die noch nicht erledigt sind (Belegt)
- **Problem:** „Personalisierung“, „Passende Extras“ und „Dein Bike & Infos“ zeigen von Anfang an ein graues Häkchen, obwohl dort noch eine Pflichtfrage offen ist. Foto: `05-produkt-buddy-handy.jpg`.
- **Was der Kunde merkt:** Es sieht fertig aus, also überspringt er die Schritte und bekommt später den Fehler aus Punkt 7.
- **Lösung:** offene Schritte mit Nummer zeigen, Häkchen erst nach „Weiter“.
- **Aufwand:** klein

### 9. Keine Zahl am Warenkorb-Symbol (Belegt)
- **Problem:** Das Symbol im Kopf zeigt nie, ob etwas im Korb liegt (`kopf.html:10`). Der schwebende Korb-Knopf des Plugins ist auf der geprüften Warenkorbseite ausgeblendet.
- **Was der Kunde merkt:** Kommt er später zurück, sieht er seinen Korb nicht.
- **Lösung:** Anzahl anzeigen und nach jeder Änderung aktualisieren.
- **Aufwand:** klein bis mittel

### 10. SeatGlow: keine Lieferzeit und kein Versandhinweis beim Preis (Belegt, auch im heutigen Shop so)
- **Problem:** Buddy zeigt Lieferzeit und Versandkosten über dem Kaufknopf, SeatGlow nicht. Foto: `06-produkt-seatglow-handy.jpg`. Weitere Teile habe ich nicht geprüft.
- **Was der Kunde merkt:** Die Versandkosten von 13,90 € sieht er erst im Warenkorb.
- **Lösung:** die Zeile wie bei Buddy auch bei Teilen und Zubehör zeigen. Die echte Lieferzeit musst du vorgeben. Das ist auch rechtlich wichtig.
- **Aufwand:** klein

### 11. Versandtabelle ist am Handy abgeschnitten (Belegt)
- **Problem:** Die Tabelle ist 522 px breit, Platz sind 358 px. Die Spalte „Paket“ ist erst nach seitlichem Wischen zu sehen, darauf weist nichts hin. Foto: `09-versand-handy.jpg`.
- **Lösung:** am Handy je Land untereinander zeigen oder Abstände verkleinern.
- **Aufwand:** klein

### 12. Menü schließt nicht, wenn man daneben tippt (Belegt)
- **Problem:** Die abgedunkelte Fläche reagiert nicht (`skripte.html:21-28`). Zu geht das Menü nur mit demselben Menüpunkt oder der Esc-Taste.
- **Lösung:** Klick außerhalb schließt das Menü.
- **Aufwand:** klein

### 13. Leeres „Oder“ (Belegt, kommt vom Bezahl-Plugin)
- **Problem:** Im Warenkorb und auf Produktseiten steht „Oder“, ohne dass etwas danebensteht. Apple Pay und Google Pay sind auf den Aufnahmen nicht sichtbar. Fotos: `08-warenkorb-handy.jpg`, `05-produkt-buddy-handy.jpg`.
- **Was der Kunde merkt:** Es wirkt, als fehle ein Knopf.
- **Lösung:** „Oder“ nur zeigen, wenn wirklich ein Knopf da ist. Auf echtem iPhone und Android gegenprüfen.
- **Aufwand:** klein

## C. Tempo

### 14. Zu große Bilder (Belegt)
- **Problem:** gemessen nach 5 Sekunden, ohne zu scrollen:

| Seite | Bilder am Handy | Bilder am PC |
|---|---|---|
| Dekore für dein Bike | 7,4 MB | 7,0 MB |
| Buddy | 6,8 MB | 13,8 MB |
| Startseite | 2,3 MB | 2,4 MB |

  - Auf der Bike-Seite werden 1600 px breite Bilder in 173 px breiten Karten gezeigt.
  - Bei Buddy lädt ein einzelnes Foto für den Felgenaufkleber 1,7 MB (`IMG_9810-scaled.jpg`, `05-produkt-buddy.html:3105`).
- **Was der Kunde merkt:** langsames Laden und Datenverbrauch im Mobilnetz.
- **Lösung:** Kartenbilder in 400 und 800 px ausliefern (`srcset`), Bilder weiter unten erst beim Scrollen laden, das Felgenfoto klein speichern.
- **Aufwand:** mittel

### 15. Viel Design-Code auf jeder Seite (Belegt)
- **Problem:** `stil.css` hat rund 136 KB und steht direkt in jeder Unterseite. Der Browser kann das nicht getrennt zwischenspeichern. Mit Runde 10 und 11 sind es bei Buddy 152 KB.
- **Lösung:** als eigene CSS-Datei ausliefern.
- **Aufwand:** mittel

### 16. Alter Slider läuft auf der Startseite unsichtbar mit (Belegt, Theme)
- **Problem:** Die Vorschau blendet den alten Slider nur aus (`geruest…:65`). Sein Code und eine zweite Hauptüberschrift bleiben in der Seite (`01-startseite.html:2067` und `:2098`).
- **Lösung:** Slider auf der neuen Startseite gar nicht ausgeben.
- **Aufwand:** klein bis mittel

Nicht messbar: die echte Ladezeit nach dem Livegang. In der Vorschau ist WP Rocket absichtlich aus.

## D. Bedienbarkeit

### 17. Mit der Tastatur sieht man nicht, wo man ist (Belegt, Fehler im Theme)
- **Problem:** `storefront-child/style.css:12-15` schaltet mit `* { outline: none !important }` überall den Auswahlrahmen aus. Der blaue Rahmen der Vorschau kommt dagegen nicht an. Im Test war er bei allen 14 geprüften Menüpunkten unsichtbar.
- **Lösung:** diese Zeile im Theme entfernen, danach den heutigen Shop kurz ansehen.
- **Aufwand:** klein

### 18. Kleinigkeiten (Belegt)
- Das Mengenfeld im seitlichen Warenkorb hat keine Beschriftung für Vorleseprogramme (Plugin).
- Kleine Textlinks sind nur 17 bis 20 px hoch, zum Beispiel „Versandkosten berechnen“ und „Deine gesetzlichen Gewährleistungsrechte“. Besser sind mindestens 24 px.
- SeatGlow siezt den Kunden, der übrige Shop duzt. Das ist ein Produkttext, also deine Entscheidung.

**In Ordnung:** Farbpunkte sind 36 px groß, das Blau #2475C9 ist auf Weiß gut lesbar, keine der 11 Seiten lässt sich am Handy seitlich verschieben. Texte auf Bildern habe ich nicht gemessen.

## E. iPhone, Safari und Firefox

Beides konnte ich nicht testen. Beim Lesen aufgefallen:

### 19. Ladeanzeige am Warenkorb-Knopf (Vermutung)
- **Problem:** Sie hängt am Ereignis `beforeunload` (`snippet-64-runde11.php:76-81`). Safari am iPhone löst das nicht zuverlässig aus.
- **Was der Kunde merkt:** Der Knopf reagiert scheinbar nicht. Die Bestellung selbst sollte trotzdem gehen.
- **Lösung:** zusätzlich `pagehide` nutzen und am echten iPhone testen.
- **Aufwand:** klein

### 20. Doppelte Formularfelder werden abgeschaltet (Vermutung)
- **Problem:** Kommt eine Feld-Kennung im Formular zweimal vor, schaltet `skripte.html:38` das zweite Feld samt Eingaben ab. Lädt Gravity Forms das Formular neu, könnte es das falsche treffen.
- **Lösung:** Ursache der Doppelung suchen. Je Formular einmal bis in den Warenkorb testen.
- **Aufwand:** mittel

## F. Sicherheit

Keine schwere Lücke gefunden. Der Schlüssel wird sicher verglichen, die Umschaltung für dein Konto ist geschützt, das Cookie ist für Skripte nicht lesbar. (Belegt am Stand 27.12., am aktuellen Snippet prüfen.)

### 21. Der geheime Link ist ein Dauerschlüssel (Belegt)
- **Problem:** Der Schlüssel steht im Link und unverändert im Cookie, 30 Tage lang (`geruest…:27`). Wer den Link hat, kann ihn weitergeben.
- **Lösung:** Schlüssel nach der Testphase tauschen. Beim Livegang Link, Cookie und Schalter ganz entfernen.
- **Aufwand:** klein

### 22. Bestellungen in der Vorschau sind echt (Belegt)
- **Lösung:** Tester darauf hinweisen und Testbestellungen vorher mit dir absprechen.

## G. Google

### 23. Zwei Hauptüberschriften (Belegt)
- **Problem:** Startseite: der alte Slider „Get your New style“ und die neue Überschrift. Semi Custom: „Semi Custom Dekor“ und unsichtbar „Semi Custom Dekore“ aus der Kategorie-Beschreibung (`03-kategorie-semi-custom.html:2862` und `:2943`).
- **Lösung:** je Seite nur eine Hauptüberschrift.
- **Aufwand:** klein

### 24. Shop-Seite ohne Google-Beschreibung (Belegt, Yoast)
- **Problem:** Der Titel ist nur „Shop - Wiesi Factory Customs“, eine Beschreibung fehlt (`02-shop.html`).
- **Lösung:** Titel und Beschreibung in Yoast eintragen.
- **Aufwand:** klein

### 25. Zwei Seiten für dasselbe (Belegt)
- **Problem:** `/dekore-fuer-dein-bike/` und die Kategorie Semi Custom zeigen beide Bike-Auswahl und Dekore. Die neuen Menüs führen fast nur zur ersten. Auf der Kategorie steht „32 Ergebnisse“, in ihrer Google-Beschreibung „33 Designs“.
- **Was der Kunde merkt:** Je nach Weg sieht er zwei verschiedene Übersichten.
- **Lösung:** eine zur Hauptseite machen und die andere klar darauf verlinken. Adressen bleiben gleich.
- **Aufwand:** mittel

**In Ordnung:** Preis, Verfügbarkeit, Versand und Bewertungen sind bei Buddy für Google hinterlegt. Alle Seiten haben eine eindeutige Hauptadresse.

## H. Code

### 26. Kopf, Fuß und Menü dreifach (Belegt)
- **Problem:** Der Fuß ist in allen drei Fassungen gleich. Beim Kopf weicht die Startseite ab: Die 10 Marken-Links zeigen auf `#bike` statt auf die Bike-Seite. Auch die Menü-Listen stehen dreimal im Code.
- **Folge:** Jede Änderung muss dreimal gemacht werden. So bleiben Fehler wie Punkt 3 leicht stehen.
- **Lösung:** Kopf, Fuß und Menü nur in Snippet 61 pflegen und in die beiden Seiten einsetzen.
- **Aufwand:** mittel

### 27. CSS aus vielen Runden übereinander (Belegt)
- **Zahlen:** `stil.css` hat 1.743-mal `!important` und 126 mehrfach vorhandene Selektoren. Startseite und Shop-Seite teilen sich 717 gleiche Regeln.
- **Lösung:** erst nach dem Livegang aufräumen, Runde für Runde mit Bildvergleich. Vorher ist das Risiko größer als der Nutzen.
- **Aufwand:** groß

### 28. Zwei Snippets für dieselbe Sache (Belegt)
- **Problem:** Snippet 62 (live) und 63 (Vorschau) halten beide das Produktbild fest. Heute schließen sie sich über `wfn_an()` aus.
- **Lösung:** Beim Livegang prüfen, dass nur eines läuft, und 62 dann ausschalten.
- **Aufwand:** klein

## I. Livegang

Vor dem Umschalten:

- [ ] Punkte 1 bis 5 erledigt
- [ ] Vollständiges Backup von Dateien und Datenbank
- [ ] Einverständnis der Besitzer der gezeigten Bikes
- [ ] Google-Sterne abgeglichen
- [ ] Je eine Testbestellung mit Semi Custom, Full Custom und Teil, mit dir abgesprochen
- [ ] Test auf echtem iPhone, Android und in Firefox: Menü, Farbwahl, Formular, Warenkorb, Kasse
- [ ] Rückweg notiert: welche Snippets auszuschalten sind

Nach dem Umschalten:

- [ ] WP Rocket leeren und prüfen, dass kein `noindex` mehr gesendet wird
- [ ] Geheimen Link, Cookie und Hinweisbalken entfernen
- [ ] Prüfen, ob die privaten Testseiten 17337 und 17864 weiter gebraucht werden. Der jetzige Code holt Startseite und Shop-Seite daraus, also nicht löschen

**Nebenbei, für die AGB:** Punkt 14 verweist auf die EU-Plattform zur Online-Streitbeilegung (`11-kasse.html:3335`). Diese Plattform wurde meines Wissens im Juli 2025 eingestellt. Bitte rechtlich prüfen lassen.

## Die fünf Dinge, die ich vor dem Livegang zuerst machen würde

1. **Livegang sauber bauen:** Design an, aber ohne Google-Sperre und ohne Cache-Sperre (Punkt 1).
2. **Erfundene Kaufmeldung löschen** (Punkt 2).
3. **Bike von der Startseite mitnehmen** bis ins Formular (Punkt 6).
4. **Bilder verkleinern** auf der Bike-Seite und bei Buddy (Punkt 14).
5. **Auf echtem iPhone und Android bis in den Warenkorb testen**, danach eine abgesprochene Testbestellung. Dabei die Punkte 3, 7 und 9 gleich mitmachen.
