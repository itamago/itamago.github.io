# Goban - Politique de confidentialité

*Dernière mise à jour : [DATE]*

Goban est un jeu de go qui s'exécute sur votre ordinateur. La présente politique explique quelles données Goban traite, où elles vont, et quels sont vos droits.

## Responsable du traitement

Pacôme Danhiez, éditeur de Goban. Contact : [contact@itamago.com](mailto:contact@itamago.com).

## Ce qui reste sur votre ordinateur

- **Vos parties** : enregistrées en fichiers SGF dans `Documents\Goban\Games`, avec votre rang face à KataGo ; un fichier de partie ouvert depuis un autre dossier est enregistré dans ce dossier. Vos parties contre KataGo, le moteur de go de Goban, se jouent sur cet ordinateur, sur sa carte graphique ou son processeur : rien de ces parties n'est envoyé ailleurs.
- **Vos réglages** : enregistrés dans un fichier sur cet ordinateur, dans `%LOCALAPPDATA%\Itamago\Goban`.
- **Le journal** : un fichier texte écrit sur cet ordinateur, `Goban.log` dans `%LOCALAPPDATA%\Itamago\Goban`, pour aider à corriger les problèmes. Chaque lancement de Goban garde le précédent sous le nom `Goban.previous.log` et remplace le plus ancien. Il ne contient ni mot de passe, ni jeton de connexion, ni message de discussion. La fenêtre À propos de Goban ouvre son dossier.
- **Les rapports de plantage** : si Goban s’arrête de façon inattendue, un rapport de plantage (un minidump : une partie de ce que Goban avait en mémoire à cet instant) est écrit dans `%LOCALAPPDATA%\Itamago\Goban\crashes`. Il peut contenir un fragment de ce que Goban affichait, comme un message de discussion. Il reste sur cet ordinateur : Goban ne l’envoie jamais, et c’est vous qui choisissez de l’envoyer ou non à son éditeur.

Goban n'envoie rien à son éditeur. Il n'a ni publicité, ni outil d'analyse, ni suivi.

## Ce qui est transmis à Online-Go.com

Goban permet de jouer en ligne par l'intermédiaire de l'Online Go Server (« OGS », https://online-go.com), un service tiers.

- **Au démarrage de Goban**, il se connecte à online-go.com pour afficher les parties en direct : sans aucun compte, ou avec le vôtre si votre session est restée ouverte. Comme pour tout site web, OGS reçoit alors l'adresse IP de votre connexion.
- **Lorsque vous vous connectez**, la page de connexion d'OGS s'ouvre dans votre navigateur : Goban ne voit jamais votre mot de passe. OGS remet ensuite à Goban des jetons de connexion. Pour que votre session reste ouverte d'un lancement à l'autre, Goban en conserve un dans le Gestionnaire d'identification de Windows, protégé par votre compte Windows ; les autres restent en mémoire tant que Goban s'exécute. Aucun n'est jamais écrit dans un fichier ni dans le journal. La déconnexion l'efface de cet ordinateur et demande à OGS de le révoquer.
- **Lorsque vous jouez, regardez une partie, lancez un défi ou discutez**, Goban envoie vos coups, vos défis et vos messages de discussion à OGS, qui les montre aux autres joueurs.

Ce que fait OGS de ces données est décrit dans sa propre politique de confidentialité : https://online-go.com/docs/privacy-policy.

## Les composants de Microsoft

Goban exécute KataGo au moyen d'ONNX Runtime et de DirectML, des composants de Microsoft.

- Goban désactive la télémétrie d'ONNX Runtime.
- DirectML peut envoyer des données de diagnostic à Microsoft, selon ce que permettent les paramètres de données de diagnostic de Windows. Consultez la déclaration de confidentialité de Microsoft : https://aka.ms/privacy.

## Steam et le Microsoft Store

Si vous avez obtenu Goban par Steam ou par le Microsoft Store, cette plateforme gère votre compte et les mises à jour, selon sa propre politique de confidentialité.

## Vos droits

Goban ne conserve aucune donnée vous concernant en dehors de votre ordinateur : désinstaller Goban et supprimer ses dossiers supprime les données ci-dessus. Si votre session OGS est restée ouverte, déconnectez-vous d'abord, ou supprimez l'entrée qui commence par Goban/OGS dans le Gestionnaire d'informations d'identification de Windows.

Pour les données détenues par OGS, Steam ou Microsoft, adressez-vous à eux.

Pour toute question sur cette politique, ou pour exercer vos droits au titre du Règlement général sur la protection des données (accès, rectification, effacement, opposition), contactez [contact@itamago.com](mailto:contact@itamago.com). Vous pouvez également introduire une réclamation auprès de votre autorité de protection des données ; en France, la CNIL.

## Modifications

Toute modification de la présente politique est publiée sur cette page avec sa date, et annoncée dans les notes de version de Goban.
