# Goban - Zásady ochrany osobních údajů

*Naposledy aktualizováno: 21. prosince 2026*

Goban je hra go, která běží na Vašem počítači. Tyto zásady vysvětlují, jaké údaje Goban zpracovává, kam směřují a jaká máte práva.

## Kdo odpovídá

Pacôme Danhiez, vydavatel Gobanu. Kontakt: [contact@itamago.com](mailto:contact@itamago.com).

## Co zůstává na Vašem počítači

- **Vaše partie**: ukládají se jako soubory SGF do `Documents\Goban\Games`, spolu s Vaší hodností proti KataGo; soubor partie, který otevřete z jiné složky, se uloží do této složky. Vaše partie proti KataGo, go enginu Gobanu, se hrají na tomto počítači, na jeho grafické kartě nebo procesoru: nic z nich se nikam neodesílá.
- **Vaše nastavení**: ukládá se do souboru na tomto počítači, v `%LOCALAPPDATA%\Itamago\Goban`.
- **Protokol**: textový soubor zapisovaný na tomto počítači, `Goban.log` v `%LOCALAPPDATA%\Itamago\Goban`, který pomáhá odstraňovat problémy. Každé spuštění Gobanu ponechá předchozí protokol jako `Goban.previous.log` a nahradí starší. Neobsahuje žádné heslo, žádný přihlašovací token ani žádnou zprávu chatu. Okno O hře Goban otevře jeho složku.
- **Hlášení o pádu**: pokud se Goban neočekávaně zastaví, zapíše se hlášení o pádu (minidump: část toho, co Goban v tu chvíli držel v paměti) do `%LOCALAPPDATA%\Itamago\Goban\crashes`. Může obsahovat zlomek toho, co Goban zobrazoval, například jméno hráče. Zůstává na tomto počítači: Goban jej nikdy neodesílá a Vy sami rozhodujete, zda jej vydavateli pošlete.

Goban vydavateli nic neodesílá. Neobsahuje žádnou reklamu, žádnou analytiku a žádné sledování.

## Co směřuje na Online-Go.com

Goban hraje online prostřednictvím Online Go Server („OGS“, https://online-go.com), služby třetí strany.

- **Při spuštění Gobanu** se Goban připojí k online-go.com, aby zobrazil živé partie: bez jakéhokoli účtu, nebo s Vaším, pokud jste zůstali přihlášeni. Jako každý web pak OGS získá IP adresu Vašeho připojení.
- **Když se přihlásíte**, otevře se ve Vašem prohlížeči přihlašovací stránka OGS: Goban nikdy nevidí Vaše heslo. OGS pak Gobanu předá přihlašovací tokeny. Abyste zůstali přihlášeni od jednoho spuštění ke druhému, Goban jeden z nich uchovává ve Správci pověření systému Windows (Windows Credential Manager), chráněný Vaším účtem Windows; ostatní zůstávají v paměti, dokud Goban běží. Žádný se nikdy nezapisuje do souboru ani do protokolu. Odhlášení jej z tohoto počítače smaže a požádá OGS o jeho odvolání.
- **Když hrajete, sledujete nebo vyzýváte**, Goban odesílá Vaše tahy a Vaše výzvy na OGS, který je zobrazuje ostatním hráčům.

To, co OGS s těmito údaji dělá, popisují jeho vlastní zásady ochrany osobních údajů: https://online-go.com/docs/privacy-policy.

## Komponenty společnosti Microsoft

Goban spouští KataGo prostřednictvím ONNX Runtime a DirectML, komponent společnosti Microsoft.

- Goban vypíná telemetrii ONNX Runtime.
- DirectML může odesílat diagnostická data společnosti Microsoft, podle toho, co povolují nastavení diagnostických dat systému Windows. Viz prohlášení o ochraně osobních údajů společnosti Microsoft: https://aka.ms/privacy.

## Steam a Microsoft Store

Pokud jste Goban získali prostřednictvím Steamu nebo Microsoft Storu, tato platforma spravuje Váš účet a aktualizace, podle vlastních zásad ochrany osobních údajů.

## Vaše práva

Goban neuchovává o Vás žádná data mimo Váš počítač: odinstalováním Gobanu a smazáním jeho složek se výše uvedená data smažou. Pokud jste zůstali přihlášeni k OGS, nejprve se odhlaste, nebo ve Správci pověření systému Windows smažte položku začínající na Goban/OGS.

Pokud jde o data držená OGS, Steamem nebo Microsoftem, obraťte se na ně.

S jakoukoli otázkou k těmto zásadám, nebo pokud chcete uplatnit svá práva podle obecného nařízení o ochraně osobních údajů (přístup, oprava, výmaz, námitka), se obraťte na [contact@itamago.com](mailto:contact@itamago.com). Můžete také podat stížnost u svého orgánu pro ochranu osobních údajů; ve Francii je to CNIL.

## Změny

Změna těchto zásad je zveřejněna na této stránce s uvedením data a oznámena v poznámkách k vydání Gobanu.
