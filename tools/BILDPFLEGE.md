# Bildpflege

Die freigegebenen Fotobeispiele werden aus `assets/kaufhilfe/fotobeispiele.json`
ergänzt. Quellen und Lizenzen erscheinen am Foto. Die Fotos dienen der Orientierung
und zeigen keine anderen Modelle als die Bildunterschrift.

Der Workflow `Website-Pflege` prüft Bilddateien und Nachweise bei Änderungen
und zweimal täglich. Die Zusammenfassung nennt auch Produktkarten ohne Bild.

Für die Amazon-Bilder benötigt der optionale Veröffentlichungsjob genehmigten
Creators-API-Zugang. In GitHub Actions werden `AMAZON_CREATORS_CLIENT_ID`
und `AMAZON_CREATORS_CLIENT_SECRET` als Secrets sowie bei Bedarf
`AMAZON_CREATORS_VERSION` als Variable hinterlegt. GitHub Pages muss
GitHub Actions als Quelle verwenden. Erst danach die Variable
`CREATORS_PAGES_ENABLED=true` setzen und den Workflow manuell testen.
Die API-Bilder werden aus den aktuellen URLs eingebunden und nicht in Git
gespeichert. Der Job erneuert sie zweimal täglich. Fehler im Job zeitnah prüfen,
damit zwischengespeicherte Bildlinks die zulässige Dauer von 24 Stunden
nicht überschreiten. Bei fehlgeschlagenem Abruf wird kein neuer Stand publiziert.

Nur Karten mit einem direkten, zum Partner-Tag gehörenden Amazon-Produktlink
werden angereichert. Suchlinks ohne ASIN benötigen zunächst eine geprüfte
Produktzuordnung. Die API-Verfügbarkeit und Limits können die Abdeckung begrenzen.
