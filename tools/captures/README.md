# Images et films de Goban pour le site

Une instance isolée de Goban (réglages, parties, photos et profil Online-Go.com à part, port 8771), pilotée par son serveur MCP. Il faut une build Development de Goban, Python avec Pillow et NumPy, FFmpeg.

1. Copier ce dossier hors du dépôt : les captures pèsent plusieurs gigaoctets et s'écrivent à côté des scripts.
2. Y mettre la build dans `bin/` (`GOBAN_EXE` : son nom, `Goban_clean2.exe` par défaut).
3. Donner `ITAMAGO_SITE` (ce dépôt), `EASE` (le dépôt d'Ease) et `FFMPEG` dans l'environnement.

Films : le mode photo enregistre aussi son interface. Ceux du site viennent d'une build de travail où `GOBAN_SITE_CLEAN=1` la retire et où `GOBAN_SITE_PATH` fait suivre à la caméra un trajet lu dans un fichier ; le correctif est dans Ease, `work_dir/site-captures/goban-films.patch`.

## Les parties

`games.json` : KataGo joue les deux couleurs. `selfplay.py <nom> <taille> <coups> <graine> [fautes]` en joue une autre ; `board.py <nom> <coups>` la dessine à plat, pour la juger avant de tourner. `main` est sur tous les goban 19 × 19, `review` (trois fautes de Noir, mesurées) sert à l'analyse, à la revue et à la fin de partie, les autres remplissent la liste des parties. `sgf.py` les écrit comme Goban.

## L'ordre

| Script | Ce qu'il fait |
|---|---|
| `launch.py <lieu> [seconde]` | lance l'instance ; la seconde fixe la vie du bar (109 : le grand poisson passe pendant le film) |
| `season.py` | neuf jours par saison (page Dev) : l'érable garde sa couleur toute la journée. À relancer après chaque `launch.py` |
| `opening.py e`, puis `films.py hero` | les trois images de l'ouverture et leurs boucles, la caméra au même endroit du monde |
| `photos.py photos [noms]` | les photos à soi ; les autres sont celles de la fiche du Store |
| `days.py TeaRoom,Classroom,CyberBar 96` | les huit heures de chaque saison |
| `route.py`, puis `path.py path …` | l'école (le trajet de sa visite) et le bar (`bar_path.txt`), 20 s |
| `analysis.py`, puis `scenes.py` | l'analyse dans les trois lieux ; `scenes.py` affiche les positions de `MOVES` dans `inline-previews.js` |
| `ui.py games`, `summary`, `timeline`, `rules`, `graphics`, `sheet`, `lesson`, `teaching` | les fenêtres dans les quinze langues ; `timeline` juste après `summary` |
| `images.py`, `images_ui.py`, `share.py`, `encode.py` | les fichiers du site |

Le film de la salle de thé vient de `Tools/goban-record-visit.ps1` d'Ease (graine 7, automne 16 h 50, profondeur de champ pendant la visite).

À vérifier sur chaque image : la partie, l'absence d'araignée ou de visiteur devant l'objectif, aucune bouteille d'alcool dans le bar, et les nombres cités par les textes de remplacement (`home.learn.shots`, `home.games.shots`).
