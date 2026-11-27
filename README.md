# itamago.com

Site du studio itamago et de son jeu Goban, publié depuis la racine de la branche `master` de ce dépôt par GitHub Pages. Le domaine personnalisé est défini dans `CNAME`.

Tout ce qui est poussé sur `master` est en ligne : travailler sur une branche, vérifier l'aperçu, puis fusionner.

## Aperçu local

```powershell
py -3 tools/serve.py
```

Ouvrir <http://127.0.0.1:4173/>, accessible depuis cet ordinateur seulement. La racine choisit la langue du navigateur ; `/fr/`, `/en/` et `/ja/` s'ouvrent directement. Le serveur demande au navigateur de revérifier chaque fichier : une page régénérée s'affiche au rechargement suivant. Une adresse absente renvoie `404.html`, comme GitHub Pages.

## Générer le site

Python 3, bibliothèque standard seulement.

```powershell
py -3 tools/sync_goban.py
```

Recopie depuis le dépôt Ease (par défaut `..\ease`, sinon `--ease <chemin>`) le contrat de licence, la politique de confidentialité, les notes de version et les licences tierces de Goban dans `content/goban/`, et les textes de licence dans `goban/licenses/`. Les traductions viennent avec eux : dans Ease, elles portent le nom du texte anglais avec la langue avant l'extension (`EULA.fr.txt`, `PRIVACY.ja.md`, `RELEASE_NOTES.fr.md`). Une traduction qu'Ease n'a plus est retirée de `content/goban/`, et `build.py` retire sa page. Le bloc de relecture en tête d'un brouillon n'est jamais copié : `content/goban/drafts.json` note seulement quels textes en avaient un. Ease n'est que lu.

```powershell
py -3 tools/build.py
```

Écrit les pages à la racine du dépôt. La génération échoue si un fichier publié nomme l'employeur. Elle signale aussi les caractères que les polices du site ne couvrent pas encore. Les liens vers `site.css`, `fonts.css` et `site.js` portent une version tirée de leur contenu (`?v=…`) : relancer la génération après chaque modification de ces fichiers, pour que les navigateurs ne gardent pas l'ancienne version en cache.

```powershell
py -3 tools/build.py --fonts
```

Génère en plus les polices du site, à relancer quand les textes changent : des sous-ensembles de Noto Sans JP (400, 500) et de Shippori Mincho (600), lus dans `ease\projects\Goban\assets\fonts`, réduits aux caractères des pages. Chaque police est découpée en trois fichiers (latin, quelques caractères japonais présents sur toutes les pages, reste du japonais) : une page française ou anglaise ne télécharge pas le japonais. Demande `fontTools` et `brotli` (`py -3 -m pip install --user fonttools brotli`).

```powershell
py -3 tools/build.py --preview
```

Écrit en plus la page de Goban avec chacune des deux bannières, pour les comparer dans l'aperçu local : <http://127.0.0.1:4173/_preview/fade/fr/> (fondu enchaîné de douze images) et <http://127.0.0.1:4173/_preview/seasons/fr/> (les mêmes images par saison et par heure, au choix du visiteur). Le dossier `_preview/` est ignoré par git : il n'est jamais publié. La bannière publiée est celle de `goban.banner` dans `src/site.json` (`fade` ou `seasons`).

## Organisation

| Chemin | Contenu |
|---|---|
| `src/site.json` | réglages : adresse du site, contact, liens Steam et Microsoft Store, version, taille, langues du jeu, bannière (`fade` ou `seasons`), encadré de fair-play |
| `src/i18n/fr.json`, `en.json`, `ja.json` | tous les textes du site, un fichier par langue |
| `content/goban/` | textes de Goban recopiés d'Ease, en Markdown (`eula.en.md`, `privacy.en.md`, `release-notes.en.md`) et en texte (`notices.en.txt`), avec leurs traductions (`eula.fr.md`, `eula.ja.md`…) |
| `tools/` | `sync_goban.py`, `build.py`, `md.py` (rendu Markdown et notices), `fonts.py` (polices), `serve.py` (aperçu local), `grain.py` (grain du papier) |
| `assets/site/` | `site.css`, `site.js` (choix de langue, bannière, vidéo de la visite), `favicon.svg`, `grain.png` (grain du papier), `fonts.css` et `fonts/` (polices générées, leurs licences OFL et `NOTICE.txt`) |
| `assets/goban/` | images de Goban : les douze plans de la bannière (2,44:1, en 1200 et 2000 px), l'analyse, les fenêtres Nouvelle partie et Graphismes, le panneau des parties, la vidéo de la visite (MP4 de 20 s, sans son) et son image, l'image de partage 1200×630 |
| `index.html` | choix de la langue (redirection selon le navigateur ou le dernier choix) |
| `fr/`, `en/`, `ja/` | page de Goban et informations légales (`legal/`) dans chaque langue |
| `goban/eula/`, `goban/privacy/`, `goban/notices/`, `goban/release-notes/` | textes de Goban en anglais, la version originale ; leurs traductions dans `goban/<texte>/fr/` et `goban/<texte>/ja/` (pas de traduction des licences tierces) |
| `goban/licenses/` | textes de licence des composants de Goban |

Ces adresses sont permanentes : le jeu et les fiches des boutiques renvoient à `https://www.itamago.com/goban/privacy/` et `https://www.itamago.com/goban/eula/`.

## Règles

- Textes factuels : le nom de la chose, puis ce qu'elle fait. Pas de slogan.
- Une seule adresse publiée : `contact@itamago.com`, le contact de `src/site.json`. `build.py` refuse toute autre adresse en `@itamago.com`, dans n'importe quel fichier du dépôt (GitHub Pages les sert tous). `sync_goban.py` remplace par le contact celle que donnerait un texte d'Ease, et le signale.
- Couleurs du style Washi de Goban ; le vermillon est réservé au sceau 碁, au point du logotype et aux états.
- Papier : un grain de points d'encre presque transparents sur le fond et les grandes surfaces (`grain.png`, écrit par `tools/grain.py`). Il fait varier chaque fond de 1,4 niveau sur 255 en moyenne, et de la même façon sur tous les fonds : à peine visible à taille réelle.
- Ombres : seulement celles de Goban, dont les valeurs sont dans `site.css`. L'ombre douce des labels (logo, sous-titres) et des grands titres (titres en Mincho, sceau) reprend `ImGui::ShadowSoft` d'Ease ; les plaques (cartes, captures) reprennent `GobanStyle::DrawShadow`. Le texte courant n'en porte pas.
- Images : uniquement des captures du jeu, légendées par le lieu, la saison et l'heure. Jamais de modèle 3D ni de texture à télécharger. Les plans d'ambiance sont des images des visites filmées dans Goban (`--record-visit` d'une build Development : une graine, une saison et une heure par visite) ; les images pleine taille, les visites filmées et le script sont gardés hors du dépôt.
- Mouvement : la bannière change d'image toutes les 5 ou 6 secondes et la vidéo se lit quand elle est à l'écran ; un bouton les arrête. Si le visiteur demande moins d'animations, rien ne bouge sans son clic. Sans JavaScript : la première image, et les contrôles natifs de la vidéo.
- Petite vie de la salle (oiseaux, insectes, visiteurs du goban…) : jamais décrite. Le site dit seulement que d'autres détails changent avec la saison et l'heure.
- Aucune ressource externe : pas de cookie, de mesure d'audience, de police ou de script d'un autre site (la page déclare une Content Security Policy `'self'`).
- Une promesse n'apparaît que lorsqu'elle est vraie : l'encadré de fair-play attend `showFairPlay`, les boutons des boutiques leurs liens, la taille et la configuration minimale leurs mesures.
- Un texte légal encore en brouillon, ou sa traduction, est publié avec le bandeau « Draft, not in force » et exclu des moteurs de recherche.
- Une traduction porte un bandeau qui le dit. Celui du contrat de licence reprend son article 14 : la version anglaise prévaut, sauf si la loi du pays impose la version dans sa langue. Les autres textes n'ont pas cette clause : leur bandeau dit seulement que l'original est en anglais.

## À faire

- Logotype : la police Segoe UI n'existe que sous Windows ; ailleurs le mot « itamago. » s'affiche dans une police de repli.
- Traductions japonaises à faire relire par un locuteur natif.
- Captures de l'interface (analyse, nouvelle partie, graphismes, parties) en anglais sur les trois pages : à refaire en français et en japonais, le jeu étant traduit.
- Ancien contenu (articles, cours de mathématiques, pages `post/`, `mathematiques/`, `kung-fu/`, `politique/`, `mockup/`) : toujours en ligne à ses adresses, plus relié depuis l'accueil, en attente d'une décision.
