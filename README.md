# Portfolio de Donovan Nguyen Van-Danh

Portfolio statique de BTS SIO, option SISR, orienté vers une recherche d’alternance ou de poste en systèmes, réseaux et sécurité. Le site présente le parcours, les projets et les documents de formation.

## Organisation

- `index.html` : présentation, projets, compétences, parcours et contact.
- `espace-bts.html` : les cinq fiches du dossier BTS et les téléchargements.
- `projets/` : dix fiches détaillées, dont le stage chez Téléo Group.
- `data/project-pages.json` : contenus des fiches, captures et documents associés.
- `assets/site.css` : styles partagés et adaptations aux petits écrans.
- `script.js` : menu, filtres, agrandissement des captures, copie de l’adresse e-mail et sommaire des fiches qui suit la lecture.
- `documents/` : CV d’alternance validé et documents PDF du BTS.
- `captures/` : preuves techniques d’origine.
- `assets/vignettes/` : vignettes WebP des captures affichées dans les fiches, et `manifest.json` qui les relie à leurs originaux.
- `scripts/build.py` : génération des pages HTML avec la bibliothèque standard de Python.
- `scripts/vignettes.py` : génération des vignettes WebP (nécessite Pillow).
- `_config.yml` : liste des dossiers internes (`docs/`, `scripts/`, `data/`) et du README que GitHub Pages ne publie pas sur le site.

Les anciennes adresses des neuf fiches sont conservées. Les ancres historiques de l’accueil restent disponibles. `style.css` redirige les anciennes références vers la feuille de style actuelle.

## Modifier les contenus

Pour une fiche de projet, modifier `data/project-pages.json`, puis lancer depuis la racine du dépôt :

```bash
python3 scripts/build.py
```

Après l’ajout ou le remplacement d’une capture, régénérer d’abord les vignettes :

```bash
python3 scripts/vignettes.py
```

Ce script nécessite Pillow (`python3 -m pip install Pillow`). Il ne recrée que les vignettes dont l’original a changé et supprime celles qui ne servent plus. Les vignettes font au plus 880 × 460 pixels, assez pour les écrans haute densité. Les captures Téléo, affichées sur toute la largeur, gardent leur taille d’origine. Si une vignette manque ou ne correspond plus à sa capture, `build.py` affiche l’original et le signale à la fin de la génération. La visionneuse et les liens des vignettes ouvrent toujours la capture d’origine.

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

Le CV public est généré par `scripts/cv.py` (ReportLab, polices Open Sans dans `scripts/fonts/`, ignoré par Git) vers `documents/CV_Donovan_Nguyen_Van-Danh.pdf`, sans numéro de téléphone. Les trois anciennes adresses de CV reçoivent une copie de cette version pour préserver les liens existants. La version complète, avec téléphone (`--complet`, numéro lu dans `CV_TELEPHONE`), ne doit jamais être écrite dans le dépôt. Les documents du BTS conservent leurs adresses.

La fiche Téléo et le CV reprennent le bilan du stage fourni par le propriétaire le 11 décembre 2026, jour de fin du stage. Les détails techniques du réseau de l’entreprise (modèles, adresses) ne sont pas publiés.

Les repères C1, C7, C11, C14 et C17 proviennent du tableau fourni. Le statut « Documenté » signale la présence de preuves, sans présumer d’une validation pédagogique. Les captures Analytics, les résultats des TP et les limites observées sont contextualisés dans les fiches.

## Hébergement

Le site reste compatible avec GitHub Pages sous le chemin `/portfolio-bts-sio/`. Les liens internes utilisent des chemins relatifs, sauf la page 404 qui retrouve explicitement la racine du dépôt. Le domaine canonique est défini par `BASE` dans `scripts/build.py`.

La propriété Google Search Console (« Préfixe de l’URL » sur `https://donovanngvd.github.io/portfolio-bts-sio/`) est validée par une balise HTML dans le `<head>` de l’accueil, générée à partir de `GOOGLE_SITE_VERIFICATION` dans `scripts/build.py`. Ne pas la retirer : Google revérifie la propriété régulièrement et la perdrait. Le sitemap à déclarer est `sitemap.xml`.

GitHub Pages publie la branche `main`. Les modifications sont préparées sur une branche de travail (actuellement `ameliorations-portfolio`), puis fusionnées vers `main` par pull request. Le CV et la mise en ligne de la refonte ont été validés par le propriétaire le 3 décembre 2026.

Les dossiers `docs/`, `scripts/` et `data/`, ainsi que ce README, restent dans le dépôt mais sont exclus du site par `_config.yml`. Le site se compose donc uniquement des pages HTML, des styles, des scripts du navigateur, des images, des captures et des PDF.

## Comportements prévus

- Sans JavaScript, la navigation, tous les projets, les documents et les images restent accessibles.
- Avec JavaScript, le menu mobile, les filtres, la visionneuse et le sommaire actif des fiches améliorent la navigation.
- La préférence système de réduction des animations est respectée.
- Aucun formulaire serveur, traceur d’audience ou service tiers n’est chargé par le portfolio.

Les essais de cette refonte sont décrits dans `docs/verification.md`.

## Partage et référencement

Les métadonnées Open Graph et Twitter de chaque page utilisent la couverture `assets/images/portfolio-social.jpg` (1200 × 630 pixels). Son source vectoriel est conservé dans `assets/images/portfolio-social.svg`. Après une modification de cette couverture, exporter à nouveau le JPEG avec les mêmes dimensions et relancer la génération. LinkedIn Post Inspector permet ensuite de rafraîchir l’aperçu mis en cache.

Chaque page conserve un titre, une description et une URL canonique propres. L’accueil identifie le propriétaire du portfolio avec des données structurées `ProfilePage` / `Person` et les liens vers ses profils publics. Le sitemap contient les douze pages utiles ; la page 404 est exclue du sitemap et porte la directive `noindex`.

Pour suivre l’indexation, le propriétaire peut vérifier la propriété de préfixe d’URL `https://donovanngvd.github.io/portfolio-bts-sio/` dans Google Search Console, puis soumettre `sitemap.xml` et inspecter l’accueil. La vérification Google et la demande d’indexation restent à effectuer depuis son compte. Un `robots.txt` placé dans ce dépôt serait servi dans un sous-répertoire et ne contrôlerait pas l’exploration de l’hôte : ne pas le présenter comme un moyen de déclaration du sitemap.
