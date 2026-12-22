# Goban - Datenschutzerklärung

*Zuletzt aktualisiert: 21. Dezember 2026*

Goban ist ein Go-Spiel, das auf Ihrem Computer läuft. Diese Erklärung beschreibt, welche Daten Goban verarbeitet, wohin sie gelangen und welche Rechte Sie haben.

## Verantwortlicher

Pacôme Danhiez, Herausgeber von Goban. Kontakt: [contact@itamago.com](mailto:contact@itamago.com).

## Was auf Ihrem Computer bleibt

- **Ihre Partien**: als SGF-Dateien in `Documents\Goban\Games` gespeichert, mit Ihrem Rang gegen KataGo; eine Partiedatei, die Sie aus einem anderen Ordner öffnen, wird in diesem Ordner gespeichert. Ihre Partien gegen KataGo, die Go-Engine von Goban, werden auf diesem Computer gespielt, auf seiner Grafikkarte oder seinem Prozessor: Nichts davon wird irgendwohin gesendet.
- **Ihre Einstellungen**: in einer Datei auf diesem Computer gespeichert, in `%LOCALAPPDATA%\Itamago\Goban`.
- **Das Protokoll**: eine auf diesem Computer geschriebene Textdatei, `Goban.log` in `%LOCALAPPDATA%\Itamago\Goban`, die bei der Behebung von Problemen hilft. Bei jedem Start von Goban wird das vorherige Protokoll als `Goban.previous.log` aufbewahrt und das ältere ersetzt. Es enthält kein Passwort, kein Anmeldetoken und keine Chatnachricht. „Über Goban“ öffnet seinen Ordner.
- **Absturzberichte**: Wenn Goban unerwartet beendet wird, wird ein Absturzbericht (ein Minidump: ein Teil dessen, was Goban in diesem Moment im Speicher hielt) in `%LOCALAPPDATA%\Itamago\Goban\crashes` geschrieben. Er kann einen Ausschnitt dessen enthalten, was Goban gerade anzeigte, etwa den Namen eines Spielers. Er bleibt auf diesem Computer: Goban sendet ihn niemals, und Sie entscheiden, ob Sie ihn an den Herausgeber senden.

Goban sendet nichts an seinen Herausgeber. Es enthält keine Werbung, keine Analysewerkzeuge und kein Tracking.

## Was an Online-Go.com geht

Goban spielt online über den Online Go Server („OGS“, https://online-go.com), einen Dienst eines Drittanbieters.

- **Beim Start von Goban** verbindet sich Goban mit online-go.com, um die Live-Partien anzuzeigen: ohne Konto oder mit Ihrem, falls Sie angemeldet geblieben sind. Wie bei jeder Website erhält OGS dabei die IP-Adresse Ihrer Verbindung.
- **Wenn Sie sich anmelden**, öffnet sich die Anmeldeseite von OGS in Ihrem Browser: Goban sieht Ihr Passwort nie. OGS gibt Goban dann Anmeldetokens. Damit Sie von einem Start zum nächsten angemeldet bleiben, bewahrt Goban eines davon in der Windows-Anmeldeinformationsverwaltung auf, geschützt durch Ihr Windows-Konto; die anderen bleiben im Speicher, solange Goban läuft. Keines wird jemals in eine Datei oder in das Protokoll geschrieben. Das Abmelden löscht es von diesem Computer und bittet OGS, es zu widerrufen.
- **Wenn Sie spielen, zusehen oder herausfordern**, sendet Goban Ihre Züge und Ihre Herausforderungen an OGS, das sie den anderen Spielern anzeigt.

Was OGS mit diesen Daten tut, ist in dessen eigener Datenschutzerklärung beschrieben: https://online-go.com/docs/privacy-policy.

## Die Komponenten von Microsoft

Goban führt KataGo über ONNX Runtime und DirectML aus, Komponenten von Microsoft.

- Goban schaltet die Telemetrie von ONNX Runtime aus.
- DirectML kann Diagnosedaten an Microsoft senden, soweit die Einstellungen für Diagnosedaten von Windows es erlauben. Siehe die Datenschutzbestimmungen von Microsoft: https://aka.ms/privacy.

## Steam und der Microsoft Store

Wenn Sie Goban über Steam oder den Microsoft Store bezogen haben, verwaltet diese Plattform Ihr Konto und die Updates, gemäß ihrer eigenen Datenschutzerklärung.

## Ihre Rechte

Goban bewahrt keine Daten über Sie außerhalb Ihres Computers auf: Wenn Sie Goban deinstallieren und seine Ordner löschen, werden die oben genannten Daten gelöscht. Wenn Sie bei OGS angemeldet geblieben sind, melden Sie sich zuerst ab oder löschen Sie den Eintrag, der mit Goban/OGS beginnt, in der Windows-Anmeldeinformationsverwaltung.

Für die von OGS, Steam oder Microsoft gespeicherten Daten wenden Sie sich bitte an diese.

Bei jeder Frage zu dieser Erklärung oder um Ihre Rechte nach der Datenschutz-Grundverordnung (Auskunft, Berichtigung, Löschung, Widerspruch) auszuüben, wenden Sie sich an [contact@itamago.com](mailto:contact@itamago.com). Sie können sich außerdem bei Ihrer Datenschutzbehörde beschweren; in Frankreich ist dies die CNIL.

## Änderungen

Eine Änderung dieser Erklärung wird mit ihrem Datum auf dieser Seite veröffentlicht und in den Versionshinweisen von Goban angekündigt.
