# Goban - Informativa sulla privacy

*Ultimo aggiornamento: 21 dicembre 2026*

Goban è un gioco del go che gira sul Suo computer. La presente informativa spiega quali dati Goban tratta, dove vanno e quali sono i Suoi diritti.

## Chi è il responsabile

Pacôme Danhiez, editore di Goban. Contatto: [contact@itamago.com](mailto:contact@itamago.com).

## Che cosa resta sul Suo computer

- **Le Sue partite**: salvate come file SGF in `Documents\Goban\Games`, con il Suo grado contro KataGo; un file di partita che Lei apre da un’altra cartella viene salvato in quella cartella. Le Sue partite contro KataGo, il motore di go di Goban, si giocano su questo computer, sulla sua scheda grafica o sul suo processore: nulla di esse viene inviato altrove.
- **Le Sue impostazioni**: salvate in un file su questo computer, in `%LOCALAPPDATA%\Itamago\Goban`.
- **Il registro**: un file di testo scritto su questo computer, `Goban.log` in `%LOCALAPPDATA%\Itamago\Goban`, per aiutare a risolvere i problemi. A ogni avvio, Goban conserva il registro precedente come `Goban.previous.log` e sostituisce quello più vecchio. Non contiene alcuna password, alcun token di accesso e alcun messaggio della chat. «Informazioni su Goban» apre la sua cartella.
- **I rapporti di arresto anomalo**: se Goban si interrompe inaspettatamente, un rapporto di arresto anomalo (un minidump: una parte di ciò che Goban conservava in memoria in quel momento) viene scritto in `%LOCALAPPDATA%\Itamago\Goban\crashes`. Può contenere un frammento di ciò che Goban stava mostrando, come il nome di un giocatore. Resta su questo computer: Goban non lo invia mai, e Lei sceglie se inviarlo al suo editore.

Goban non invia nulla al suo editore. Non contiene pubblicità, analisi né tracciamento.

## Che cosa va a Online-Go.com

Goban gioca online tramite l’Online Go Server («OGS», https://online-go.com), un servizio di terzi.

- **All’avvio di Goban**, esso si connette a online-go.com per mostrare le partite in diretta: senza alcun account, oppure con il Suo se Lei è rimasto connesso. Come con qualsiasi sito web, OGS riceve allora l’indirizzo IP della Sua connessione.
- **Quando Lei accede**, la pagina di accesso di OGS si apre nel Suo browser: Goban non vede mai la Sua password. OGS fornisce quindi a Goban dei token di accesso. Affinché Lei resti connesso da un avvio all’altro, Goban ne conserva uno nel Gestore credenziali di Windows, protetto dal Suo account Windows; gli altri restano in memoria finché Goban è in esecuzione. Nessuno viene mai scritto in un file o nel registro. La disconnessione lo elimina da questo computer e chiede a OGS di revocarlo.
- **Quando Lei gioca, osserva o lancia una sfida**, Goban invia a OGS le Sue mosse e le Sue sfide, che le mostra agli altri giocatori.

Ciò che OGS fa di questi dati è descritto nella sua informativa sulla privacy: https://online-go.com/docs/privacy-policy.

## I componenti di Microsoft

Goban esegue KataGo tramite ONNX Runtime e DirectML, componenti di Microsoft.

- Goban disattiva la telemetria di ONNX Runtime.
- DirectML può inviare dati diagnostici a Microsoft, nei limiti consentiti dalle impostazioni dei dati diagnostici di Windows. Si veda l’informativa sulla privacy di Microsoft: https://aka.ms/privacy.

## Steam e il Microsoft Store

Se Lei ha ottenuto Goban tramite Steam o il Microsoft Store, tale piattaforma gestisce il Suo account e gli aggiornamenti, secondo la propria informativa sulla privacy.

## I Suoi diritti

Goban non conserva alcun dato su di Lei al di fuori del Suo computer: disinstallare Goban ed eliminare le sue cartelle elimina i dati sopra descritti. Se Lei è rimasto connesso a OGS, si disconnetta prima, oppure elimini la voce che inizia con Goban/OGS nel Gestore credenziali di Windows.

Per i dati conservati da OGS, Steam o Microsoft, contatti direttamente questi soggetti.

Per qualsiasi domanda su questa informativa, o per esercitare i Suoi diritti ai sensi del Regolamento generale sulla protezione dei dati (accesso, rettifica, cancellazione, opposizione), contatti [contact@itamago.com](mailto:contact@itamago.com). Può inoltre presentare un reclamo alla Sua autorità di protezione dei dati; in Francia, la CNIL.

## Modifiche

Una modifica della presente informativa è pubblicata su questa pagina con la sua data e annunciata nelle note di rilascio di Goban.
