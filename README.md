# itamago.com

Site du studio itamago et de son jeu Goban, publié par GitHub Pages à chaque push sur `master` : le workflow `.github/workflows/pages.yml` publie seulement ce que `tools/publish.py` rassemble, les pages et les fichiers qu'elles utilisent. Le domaine personnalisé est réglé dans Settings → Pages du dépôt ; `CNAME` le rappelle.

Tout ce qui est poussé sur `master` est en ligne : travailler sur une branche, vérifier l'aperçu, puis fusionner. Le dépôt, lui, est public en entier sur GitHub, historique compris.

## Aperçu local

```powershell
py -3 tools/serve.py
```

Ouvrir <http://127.0.0.1:4173/>, accessible depuis cet ordinateur seulement. La racine choisit la langue du navigateur ; `/fr/`, `/en/`, `/ko/`… s'ouvrent directement. Le serveur demande au navigateur de revérifier chaque fichier : une page régénérée s'affiche au rechargement suivant. Une adresse absente renvoie `404.html`, comme GitHub Pages.

## Générer le site

Python 3, bibliothèque standard seulement.

```powershell
py -3 tools/sync_goban.py
```

Recopie depuis le dépôt Ease (par défaut `..\ease`, sinon `--ease <chemin>`) le contrat de licence, la politique de confidentialité, les notes de version et les licences tierces de Goban dans `content/goban/`, les drapeaux du jeu dans `assets/site/flags/`, et les textes de licence dans `goban/licenses/`. Les traductions viennent avec eux : dans Ease, elles portent le nom du texte anglais avec la langue avant l'extension (`EULA.fr.txt`, `PRIVACY.ja.md`, `RELEASE_NOTES.fr.md`). Une traduction qu'Ease n'a plus est retirée de `content/goban/`, et `build.py` retire sa page. Le bloc de relecture en tête d'un brouillon n'est jamais copié : `content/goban/drafts.json` note seulement quels textes en avaient un. Ease n'est que lu.

```powershell
py -3 tools/build.py
```

Écrit les pages à la racine du dépôt. La génération échoue si un fichier publié nomme l'employeur, ou si une traduction n'a pas les mêmes clés, les mêmes listes et les mêmes `{paramètres}` que l'anglais (`py -3 tools/check_i18n.py` les compare seul, et signale les textes restés en anglais). Elle signale aussi les caractères que les polices du site ne couvrent pas encore. Les liens vers `site.css`, `fonts.css` et `site.js` portent une version tirée de leur contenu (`?v=…`) : relancer la génération après chaque modification de ces fichiers, pour que les navigateurs ne gardent pas l'ancienne version en cache.

```powershell
py -3 tools/build.py --fonts
```

Génère en plus les polices du site, à relancer quand les textes changent : des sous-ensembles des polices de Goban, lues dans `ease\projects\Goban\assets\fonts`, réduits aux caractères des pages. Chaque écriture a celles du jeu : Noto Sans JP et Shippori Mincho pour les langues latines et le japonais ; Noto Sans et Noto Serif pour le polonais, le tchèque, le vietnamien, le russe et l'ukrainien ; les Noto KR, SC et TC pour le coréen et les deux chinois. `fonts.css` sert à toutes les pages, `fonts-<écriture>.css` aux seules pages de cette écriture : une page française ne télécharge ni japonais ni coréen. Demande `fontTools` et `brotli` (`py -3 -m pip install --user fonttools brotli`).

## Langues

Les quinze langues de Goban, dans l'ordre de son menu : `langs` de `src/site.json`. `tools/langs.py` donne pour chacune son attribut `lang`, son `og:locale` et son écriture. Les adresses sont en minuscules (`/zh-hans/`).

- Le menu des langues est la combo du jeu : le drapeau et le nom de la langue, la liste dessous. Ce sont de simples liens dans un `<details>` : il s'ouvre sans JavaScript.
- `gameLanguages` de `src/site.json` dit les langues de la version **publiée** du jeu. Une page dans une autre langue montre les captures anglaises et annonce sa langue pour la prochaine version (`gameLanguageSoon`). À la sortie de cette version, compléter `gameLanguages` : la note disparaît ; ajouter alors les captures `<nom>-<langue>-<largeur>.jpg`.
- Ajouter une langue : son fichier `src/i18n/<code>.json`, sa ligne dans `tools/langs.py`, son code dans `langs`, puis `sync_goban.py` et `build.py --fonts`.

## Publication

```powershell
py -3 tools/publish.py
```

Rassemble dans `_site/` ce que GitHub Pages publie, comme le fait le workflow à chaque push sur `master`. Le point de départ : les pages qu'écrit `build.py`, rien d'autre ; l'ancien contenu sans lien avec Goban (articles, cours de mathématiques, pages `post/`, `about/`, `mathematiques/`, `kung-fu/`, `politique/`, `mockup/`) n'est plus publié depuis le 1er décembre 2026 (`LEGACY = False` dans `publish.py`). Ensuite, chaque fichier qu'une page nomme (liens, images et leur `srcset`, styles, scripts, vidéo, attributs `data-*` lus par les scripts), puis ce que ces fichiers nomment à leur tour, et les licences des polices. Un fichier qu'aucune page ne nomme n'est pas publié : `src/`, `tools/`, ce README, `content/goban/drafts.json`, `.gitignore`. Seuls les fichiers suivis par git sont pris. Si une page du site nomme un fichier absent, la publication s'arrête.

Dans les copies, `publish.py` écrit le commit publié (ses 7 premiers caractères) en bas à droite du pied de page, presque de la couleur du fond : il dit quelle version est en ligne. En local, c'est le commit extrait, suivi d'un `+` si des fichiers suivis ont changé depuis. Dans les pages du dépôt, l'emplacement reste vide.

```powershell
py -3 tools/serve.py 4174 _site
```

Sert `_site/` en local : exactement le site publié, sur <http://127.0.0.1:4174/>.

Le workflow demande, une fois, de régler Settings → Pages → Source sur « GitHub Actions ». Avec la source « Deploy from a branch », GitHub Pages servirait de nouveau tous les fichiers de `master`.

## Organisation

| Chemin | Contenu |
|---|---|
| `src/site.json` | réglages : adresse du site, contact, liens Steam et Microsoft Store, version, taille, langues du jeu, encadré de fair-play |
| `src/i18n/<langue>.json` | tous les textes du site, un fichier par langue ; l'anglais est la référence |
| `content/goban/` | textes de Goban recopiés d'Ease, en Markdown (`eula.en.md`, `privacy.en.md`, `release-notes.en.md`) et en texte (`notices.en.txt`), avec leurs traductions (`eula.fr.md`, `eula.ja.md`…) |
| `tools/` | `sync_goban.py`, `build.py`, `md.py` (rendu Markdown et notices), `fonts.py` (polices), `langs.py` (langues), `check_i18n.py` (traductions comparées à l'anglais), `publish.py` (fichiers publiés), `serve.py` (aperçu local), `grain.py` (grain du papier), `goban_model.py` (goban en 3D), `capture_scenes.py` (images 3D de la salle : scènes des aperçus, bannière) |
| `.github/workflows/pages.yml` | publication sur GitHub Pages à chaque push sur `master` |
| `assets/site/` | `site.css`, `site.js` (langues, compte des visites, bannière, vidéo de la visite), `flags/`, `favicon.svg`, `grain.png` (grain du papier), `fonts.css` et `fonts/` (polices générées, leurs licences OFL et `NOTICE.txt`) |
| `assets/site/inline-previews.*`, `assets/goban/scenes/` | La section Analyse réunit la règle d’Online-Go.com et trois aperçus dans un même cadre (revue d'une partie coup par coup, conseils de KataGo comparés au plateau seul, salle de thé l'après-midi et la nuit). Textes : `home.analysis.preview` des fichiers de langue. Scènes en WebP de 1200 et 2000 px, nommées sur la page par `build.py` pour que `publish.py` les prenne. |
| `assets/goban/` | images de Goban : les douze plans de la bannière (2,44:1, en 1200 et 2000 px : onze photos de la salle et l'analyse), la leçon, les Règles du go et la partie d'apprentissage (« Apprendre le go »), la fenêtre d'une partie libre, la liste et la fiche des parties, la frise de revue et la fin de partie (« Les parties »), la fenêtre Graphismes ; chaque capture de l'interface dans les trois langues de Goban 1.0 (`<nom>-<langue>-<largeur>.jpg`), la vidéo de la visite (MP4 de 20 s, sans son) et son image, l'image de partage 1200×630 |
| `index.html` | choix de la langue (redirection selon le navigateur ou le dernier choix) |
| `fr/`, `en/`, `ja/`, `de/`… | page de Goban et informations légales (`legal/`) dans chaque langue |
| `goban/eula/`, `goban/privacy/`, `goban/notices/`, `goban/release-notes/` | textes de Goban en anglais, la version originale ; leurs traductions dans `goban/<texte>/<langue>/` (pas de traduction des licences tierces) |
| `goban/licenses/` | textes de licence des composants de Goban |

Ces adresses sont permanentes : le jeu et les fiches des boutiques renvoient à `https://www.itamago.com/goban/privacy/` et `https://www.itamago.com/goban/eula/`.

## Règles

- Textes factuels : le nom de la chose, puis ce qu'elle fait. Pas de slogan.
- Une seule adresse publiée : `contact@itamago.com`, le contact de `src/site.json`. `build.py` refuse toute autre adresse en `@itamago.com`, dans n'importe quel fichier du dépôt (le dépôt est public). `sync_goban.py` remplace par le contact celle que donnerait un texte d'Ease, et le signale.
- Couleurs du style Washi de Goban ; le vermillon est réservé au sceau 碁, au point du logotype, au bouton Télécharger de l’accueil et aux états.
- En-tête : toujours à l'écran, il garde le bouton Télécharger à toutes les largeurs. Sur un téléphone, les liens de la page disparaissent, puis le mot « itamago. » (l'œuf reste).
- Papier : un grain de points d'encre presque transparents sur le fond et les grandes surfaces (`grain.png`, écrit par `tools/grain.py`). Il fait varier chaque fond de 1,4 niveau sur 255 en moyenne, et de la même façon sur tous les fonds : à peine visible à taille réelle.
- Ombres : seulement celles de Goban, dont les valeurs sont dans `site.css`. L'ombre douce des labels (logo, sous-titres) et des grands titres (titres en Mincho, sceau) reprend `ImGui::ShadowSoft` d'Ease ; les plaques (cartes, captures) reprennent `GobanStyle::DrawShadow`. Le texte courant n'en porte pas.
- Images : uniquement des captures du jeu, légendées par le lieu, la saison et l'heure. Jamais de modèle 3D ni de texture à télécharger. Les plans d'ambiance sont des photos du mode photo de Goban, la caméra posée, la saison et l'heure tenues (`tools/capture_scenes.py`). La vidéo de la visite vient de `Tools/goban-record-visit.ps1` d'Ease (build Development, graine 7, automne 16 h 50, profondeur de champ pendant la visite) : 20 s du film en temps réel, recadrées en 2,44:1 et encodées en H.264 sans son par ffmpeg. Les images pleine taille et les films restent hors du dépôt.
- Mouvement : la galerie change d’image toutes les 6 secondes lorsqu’elle est visible. Choisir une saison, la nuit ou une flèche met la galerie en pause. La vidéo se lit quand elle est à l’écran. Si le visiteur demande moins d'animations, rien ne bouge sans son clic. Sans JavaScript : la première image, et les contrôles natifs de la vidéo.
- Le lien « Explorer une partie » mène à la démonstration. « Apprendre le go » et « Les parties » présentent leurs captures derrière des onglets (leçon, Règles du go, partie d'apprentissage ; liste et fiche, revue, fin de partie) : le titre, le texte, les onglets et le texte de l'onglet choisi dans une colonne, sa capture à côté (en dessous sous 961 pixels). Les six captures sont coupées en 16:10 et s'affichent toutes à la même taille, au plus `GALLERY_SHOWN` de `build.py` ; la fenêtre Règles du go, plus haute, s'y montre par le haut. Les captures d’interface s’ouvrent dans une boîte de dialogue avec ajustement et taille réelle. Sans JavaScript, toutes les captures restent visibles et les liens ouvrent les fichiers originaux.
- Les aperçus restent dans leur section. Changer d’onglet ne déplace pas la page. Sans JavaScript, la section affiche les conseils de KataGo et leur légende.
- Images 3D de la salle : `py -3 tools/capture_scenes.py` capture à nouveau, dans une copie d'une build Development de Goban, les scènes des aperçus (même partie, même place, été 15 h 30 figé, sans visiteur ni dérive de la lumière), les deux scènes de la salle (`day`, `night`) et les onze photos de la bannière ; le détail des réglages est en tête du script. Il affiche ensuite les positions des pierres pour `MOVES` dans `inline-previews.js`.
- Captures de l'interface (3 langues) : faites le 2026-12-17 dans une instance isolée de Goban (Development, réglages, parties et profil Online-Go.com à part, fenêtre de 3200 × 1800 en LDR), pilotée par son serveur MCP, la langue changée par le menu de la barre du haut. Le recadrage évite ce que seule une build Development affiche (onglet Dev, menus et pastilles de la barre d'état, jauge du GPU en haut à gauche de la vue). Leçon : chapitre 2, étape 2 (`goban_lesson`) ; partie d'apprentissage : 9 × 9, 5 kyu, le coup B2 puis « La suite » ; fin de partie et revue : la partie 13 × 13 de 22 h 06 reprise puis abandonnée, KataGo la relit ; la fiche d'une partie et les infobulles sont capturées dans un même `gui_batch` que le survol.
- Petite vie de la salle (oiseaux, insectes, visiteurs du goban…) : jamais décrite. Le site dit seulement que d'autres détails changent avec la saison et l'heure.
- Aucune ressource externe : pas de cookie, de police ou de script d'un autre site (la page déclare une Content Security Policy `'self'`).
- Visites comptées par GoatCounter (compte `goatcounter` de `src/site.json`, tableau de bord sur <https://itamago.goatcounter.com>) : `site.js` envoie lui-même la page, le site d'origine et le clic vers le Microsoft Store à son adresse `/count`, la seule que la Content Security Policy autorise ; jamais leur script, ni la taille de l'écran. Rien n'est envoyé en local, ni par un navigateur qui demande à ne pas être suivi. Ce que dit la page légale (`sitePrivacyCounted`) doit rester exact : le relire avant d'activer une option de collecte de GoatCounter (langue, tailles, pages vues individuelles). Avec `goatcounter` à `null`, rien n'est compté et la page légale le dit.
- Une promesse n'apparaît que lorsqu'elle est vraie : les boutons des boutiques attendent leurs liens, la taille et la configuration minimale leurs mesures. L'encadré de fair-play de la section Analyse (`showFairPlay`) dit que l'analyse est réservée aux parties hors ligne : Goban coupe KataGo pendant toute partie d'OGS, jouée ou regardée, et ne l'autorise qu'une fois la partie terminée (`GobanSession::IsAnalysisAllowed`).
- Un texte légal encore en brouillon, ou sa traduction, est publié avec le bandeau « Draft, not in force » et exclu des moteurs de recherche.
- Une traduction porte un bandeau qui le dit. Celui du contrat de licence reprend son article 14 : la version anglaise prévaut, sauf si la loi du pays impose la version dans sa langue. Les autres textes n'ont pas cette clause : leur bandeau dit seulement que l'original est en anglais.

## À faire

- Logotype : la police Segoe UI n'existe que sous Windows ; ailleurs le mot « itamago. » s'affiche dans une police de repli.
- Traductions à faire relire par un locuteur natif : toutes, sauf le français et l'anglais.
- Ancien contenu (articles, cours de mathématiques, pages `post/`, `mathematiques/`, `kung-fu/`, `politique/`, `mockup/`) : retiré du site, encore dans le dépôt.
