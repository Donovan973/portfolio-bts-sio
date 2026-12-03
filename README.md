# Portfolio de Donovan Nguyen Van-Danh

Portfolio statique de BTS SIO, option SISR, orienté vers une recherche d’alternance après le BTS. Le site présente le parcours, les projets et les documents de formation.

## Organisation

- `index.html` : présentation, projets, compétences, parcours et contact.
- `espace-bts.html` : les cinq fiches du dossier BTS et les téléchargements.
- `projets/` : dix fiches détaillées, dont le stage chez Téléo Group.
- `data/project-pages.json` : contenus des fiches, captures et documents associés.
- `assets/site.css` : styles partagés et adaptations aux petits écrans.
- `script.js` : menu, filtres, agrandissement des captures et copie de l’adresse e-mail.
- `documents/` : CV déjà publié et documents du BTS.
- `captures/` : preuves techniques d’origine.
- `scripts/build.py` : génération des pages HTML avec la bibliothèque standard de Python.

Les anciennes adresses des neuf fiches sont conservées. Les ancres historiques de l’accueil restent disponibles. `style.css` redirige les anciennes références vers la feuille de style actuelle.

## Modifier les contenus

Pour une fiche de projet, modifier `data/project-pages.json`, puis lancer depuis la racine du dépôt :

```bash
python3 scripts/build.py
```

La génération met à jour les dix fiches, l’accueil, l’espace BTS, la page 404 et le sitemap. Les textes de l’accueil et la structure commune sont dans `scripts/build.py`. Une modification directe des HTML sera écrasée à la prochaine génération.

Les fichiers HTML générés sont versionnés : aucun environnement Python, Node.js ou serveur applicatif n’est requis pour consulter le site ou l’héberger.

## Prévisualiser localement

Depuis la racine du dépôt :

```bash
python3 -m http.server 8000
```

Ouvrir ensuite `http://localhost:8000/`. Pour tester la page 404 avec ses chemins absolus, servir le dossier parent sous le nom `portfolio-bts-sio` et ouvrir `http://localhost:8000/portfolio-bts-sio/404.html`.

## Documents et mises à jour

Tous les documents proposés aux visiteurs sont au format PDF : CV, tableau de synthèse et exports techniques. Les fichiers sources modifiables Word et Excel restent hors du site et du dépôt public. La génération vérifie le format PDF des liens documentaires locaux.

Les liens du site pointent pour le moment vers le CV déjà public, `documents/CV_Donovan_Nguyen_Stage_BTS_SIO_SISR.pdf`. Le nouveau CV d’alternance a été préparé séparément en PDF pour validation. Son ajout au dépôt public nécessite un accord explicite avant de remplacer ces liens. Les documents déjà présents sont conservés pour ne pas casser leurs adresses.

Le contenu a été préparé au 3 décembre 2026. Le stage Téléo est donc décrit comme en cours à cette date. Après la fin du stage, actualiser la fiche et le CV à partir du bilan réel. La formation suivante, le rythme et la date de disponibilité de l’alternance restent à préciser lorsqu’ils seront connus.

Les repères C1, C7, C11, C14 et C17 proviennent du tableau fourni. Le statut « Documenté » signale la présence de preuves, sans présumer d’une validation pédagogique. Les captures Analytics, les résultats des TP et les limites observées sont contextualisés dans les fiches.

## Hébergement

Le site reste compatible avec GitHub Pages sous le chemin `/portfolio-bts-sio/`. Les liens internes utilisent des chemins relatifs, sauf la page 404 qui retrouve explicitement la racine du dépôt. Le domaine canonique est défini par `BASE` dans `scripts/build.py`.

La branche `refonte-portfolio` contient la refonte à relire. L’ajout public du nouveau CV, puis la publication sur la branche utilisée par GitHub Pages, doivent intervenir après validation.

## Comportements prévus

- Sans JavaScript, la navigation, tous les projets, les documents et les images restent accessibles.
- Avec JavaScript, le menu mobile, les filtres et la visionneuse améliorent la navigation.
- La préférence système de réduction des animations est respectée.
- Aucun formulaire serveur, traceur d’audience ou service tiers n’est chargé par le portfolio.

Les essais de cette refonte sont décrits dans `docs/verification.md`.
