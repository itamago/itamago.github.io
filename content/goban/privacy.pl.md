# Goban - Polityka prywatności

*Ostatnia aktualizacja: 21 grudnia 2026*

Goban to gra w go, która działa na Twoim komputerze. Niniejsza polityka wyjaśnia, jakie dane przetwarza Goban, dokąd one trafiają i jakie przysługują Ci prawa.

## Kto jest odpowiedzialny

Pacôme Danhiez, wydawca Gobana. Kontakt: [contact@itamago.com](mailto:contact@itamago.com).

## Co zostaje na Twoim komputerze

- **Twoje partie**: zapisywane jako pliki SGF w `Documents\Goban\Games`, wraz z Twoją rangą w grze z KataGo; plik partii otwarty z innego folderu jest zapisywany w tym folderze. Twoje partie z KataGo, silnikiem go w Gobanie, są rozgrywane na tym komputerze, na jego karcie graficznej lub procesorze: nic z nich nie jest nigdzie wysyłane.
- **Twoje ustawienia**: zapisywane w pliku na tym komputerze, w `%LOCALAPPDATA%\Itamago\Goban`.
- **Dziennik**: plik tekstowy zapisywany na tym komputerze, `Goban.log` w `%LOCALAPPDATA%\Itamago\Goban`, pomagający naprawiać problemy. Każde uruchomienie Gobana zachowuje poprzedni dziennik jako `Goban.previous.log` i zastępuje starszy. Nie zawiera on hasła, tokenu logowania ani wiadomości czatu. „O programie Goban” otwiera jego folder.
- **Raporty o awariach**: jeśli Goban nieoczekiwanie przestanie działać, raport o awarii (minidump: część tego, co Goban miał wtedy w pamięci) jest zapisywany w `%LOCALAPPDATA%\Itamago\Goban\crashes`. Może zawierać fragment tego, co Goban wyświetlał, na przykład nazwę gracza. Pozostaje na tym komputerze: Goban nigdy go nie wysyła, a to Ty decydujesz, czy wysłać go wydawcy.

Goban nie wysyła nic swojemu wydawcy. Nie ma reklam, analityki ani śledzenia.

## Co trafia do Online-Go.com

Goban gra online za pośrednictwem Online Go Server („OGS”, https://online-go.com), usługi osoby trzeciej.

- **Przy uruchomieniu** Goban łączy się z online-go.com, aby pokazać partie na żywo: bez żadnego konta albo z Twoim, jeśli logowanie zostało zachowane. Jak w przypadku każdej strony internetowej, OGS otrzymuje wtedy adres IP Twojego połączenia.
- **Gdy się logujesz**, strona logowania OGS otwiera się w Twojej przeglądarce: Goban nigdy nie widzi Twojego hasła. OGS przekazuje następnie Gobanowi tokeny logowania. Aby logowanie było zachowane między kolejnymi uruchomieniami, Goban przechowuje jeden z nich w Menedżerze poświadczeń systemu Windows, chroniony Twoim kontem Windows; pozostałe zostają w pamięci, dopóki Goban działa. Żaden nie jest nigdy zapisywany w pliku ani w dzienniku. Wylogowanie usuwa go z tego komputera i prosi OGS o jego unieważnienie.
- **Gdy grasz, oglądasz lub rzucasz wyzwanie**, Goban wysyła Twoje ruchy i wyzwania do OGS, który pokazuje je innym graczom.

To, co OGS robi z tymi danymi, jest opisane w jego własnej polityce prywatności: https://online-go.com/docs/privacy-policy.

## Komponenty Microsoft

Goban uruchamia KataGo za pomocą ONNX Runtime i DirectML, komponentów Microsoft.

- Goban wyłącza telemetrię ONNX Runtime.
- DirectML może wysyłać dane diagnostyczne do Microsoft, zgodnie z ustawieniami danych diagnostycznych systemu Windows. Zobacz oświadczenie o ochronie prywatności Microsoft: https://aka.ms/privacy.

## Steam i Microsoft Store

Jeśli Goban pochodzi ze Steam lub Microsoft Store, ta platforma obsługuje Twoje konto i aktualizacje, zgodnie z własną polityką prywatności.

## Twoje prawa

Goban nie przechowuje żadnych danych o Tobie poza Twoim komputerem: odinstalowanie Gobana i usunięcie jego folderów usuwa powyższe dane. Jeśli logowanie do OGS jest zachowane, najpierw się wyloguj albo usuń wpis zaczynający się od Goban/OGS w Menedżerze poświadczeń systemu Windows.

W sprawie danych przechowywanych przez OGS, Steam lub Microsoft skontaktuj się z nimi.

W każdej sprawie dotyczącej niniejszej polityki lub aby skorzystać ze swoich praw wynikających z Ogólnego rozporządzenia o ochronie danych (dostęp, sprostowanie, usunięcie, sprzeciw), skontaktuj się pod adresem [contact@itamago.com](mailto:contact@itamago.com). Możesz także złożyć skargę do organu ochrony danych; we Francji jest nim CNIL.

## Zmiany

Zmiana niniejszej polityki jest publikowana na tej stronie wraz z datą i ogłaszana w informacjach o wydaniu Gobana.
