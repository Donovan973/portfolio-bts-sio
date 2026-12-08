# Vérification de la refonte

Contrôles effectués le 3 décembre 2026 sur la version de travail, avant publication.

## Structure et contenus

- 13 pages HTML, avec un titre et un seul titre principal par page.
- 463 références internes contrôlées : aucun fichier ni fragment manquant.
- Aucun identifiant dupliqué ou attribut ARIA faisant référence à un identifiant absent.
- Conservation des neuf anciennes adresses de fiches et des sept ancres historiques de l’accueil.
- Dix fiches de projets et réalisations : cinq projets sélectionnés et cinq fiches du dossier BTS.
- Les 44 captures précédemment liées et les quatre PDF de preuves restent référencés. Deux captures du site Téléo complètent le dossier.
- Les 12 entrées du sitemap correspondent à des pages existantes ; la page 404 est exclue de l’indexation.
- Syntaxe JavaScript vérifiée avec `node --check script.js` ; génération Python exécutée avec succès.

Les périodes et les formulations ont été relues en regard des sources disponibles. La planification Trello est datée 2025–2026. Le stage Téléo est en cours au 3 décembre 2026. La formation reste le BTS SIO SISR, promotion 2025–2027. La prochaine formation et le rythme d’alternance ne sont pas inventés.

Les résultats Analytics non attribuables au portfolio sont présentés comme un exemple pédagogique. Les captures GLPI, les tests de sécurité et le scénario fictif ALTIS sont décrits dans leur périmètre. « Documenté » remplace les anciennes affirmations de validation pédagogique.

## Navigation et interactions

Essais dans Chrome sur l’aperçu du site, avec le préfixe de chemin `/portfolio-bts-sio/` :

- Navigation entre l’accueil, une fiche technique et l’espace BTS.
- Filtres : 5 projets pour « Tout voir », 1 en entreprise, 2 en systèmes, 2 en réseaux et 2 en sécurité.
- Menu mobile : ouverture, fermeture par lien et par Échap, retour du focus au bouton.
- Visionneuse : image et légende affichées, fermeture par Échap et retour du focus au lien d’origine.
- Copie de l’adresse e-mail : message de succès affiché après l’écriture dans le presse-papiers.
- Aucun message d’erreur provenant de l’application relevé pendant ces essais.

## Affichage responsive et mode sans JavaScript

Les mises en page ont été contrôlées dans des fenêtres intégrées de largeur 320, 390, 768 et 1024 pixels, ainsi que dans la fenêtre d’ordinateur de 1348 pixels. Les contrôles couvrent l’accueil, l’espace BTS et une fiche technique ; les pages Téléo, Linux et 404 ont également été vérifiées à 320 pixels.

Aucun débordement horizontal du document n’a été relevé. Le tableau BTS possède son propre défilement horizontal. Le bandeau des plus petits écrans a été ajusté et vérifié après correction.

Avec les scripts désactivés, la navigation et les cinq projets restent visibles. Les filtres et le bouton de copie sont masqués. Les captures et documents restent accessibles par leurs liens ordinaires. La préférence de réduction des animations est prise en compte dans la feuille de style.

Ces essais vérifient les mises en page du navigateur. Ils ne constituent pas une certification sur tous les modèles de téléphones ou navigateurs, ni un audit complet d’accessibilité.

## CV

- CV PDF d’une page A4, recomposé avec une entrée distincte par employeur et une rubrique propre à l’expérience chez McDonald’s.
- Version finale relue et validée par le propriétaire avant autorisation de publication le 3 décembre 2026.
- Rendu de la page inspecté : pas de texte tronqué ni de débordement constaté.
- Texte sélectionnable ; liens téléphone, courriel, LinkedIn et portfolio contrôlés.
- Tous les liens de CV visent `documents/CV_Donovan_Nguyen_Alternance.pdf`. Les deux anciennes adresses de CV servent des copies identiques de la version validée pour éviter les liens obsolètes.
- Empreinte SHA-256 du PDF validé et de ses deux alias : `dde93efd61157c76268b13632ab3aec9a13c90b82eed961ccdfffe09248b5792`.
- Tous les liens de téléchargement documentaire des pages visent des PDF. Les sources Word et Excel sont exclues du site et du dépôt public, conformément au choix de présentation.

## Améliorations du 7 décembre 2026

- Accessibilité : les noms accessibles des liens reprennent désormais leur texte visible (marque, « Découvrir le projet », « Consulter la réalisation », « Voir la fiche »). Le bloc de code des fiches revient à la ligne au lieu de défiler sur mobile.
- Audit automatique axe-core 4 (règles WCAG 2.0 à 2.2 A/AA et bonnes pratiques) sur les 13 pages, à 1440 et 390 pixels de large : aucune violation, aucun débordement horizontal.
- 456 références internes (liens, images, ancres) contrôlées : aucun fichier ni fragment manquant, aucun identifiant dupliqué.
- Sommaire des fiches : la section en cours de lecture est signalée (`aria-current`). Le double décalage de défilement vers les ancres a été supprimé : une section ciblée s’affiche juste sous l’en-tête.
- Réalisations liées : grille sans colonne vide, avec le résumé de chaque fiche.
- Compétences de l’accueil : outils associés à chaque domaine, tous repris des fiches et du parcours.
- Espace BTS : les quatre exports GLPI (C1, C7) rejoignent les documents, avec la taille de chaque PDF, également indiquée sur les fiches.
- Le message de repli de la copie d’adresse vouvoie le visiteur, comme le reste du site.
- Fiches BTS (C1, C7, C11, C14, C17) et introduction de l’espace BTS : ton allégé. Les commentaires sur la portée des preuves ont été retirés ; les faits, chiffres et dates sont inchangés. Une mention courte reste là où elle évite une lecture erronée (chiffres Analytics non attribuables, chiffres du scénario ALTIS, tickets au statut « Nouveau »).

## Vignettes des captures (8 décembre 2026)

- 46 vignettes WebP générées par `scripts/vignettes.py` : 5 750 Ko d’images de galerie ramenés à 992 Ko. Exemple : la fiche Packet Tracer passe de 2 483 Ko à 323 Ko de captures.
- Les 46 captures des fiches se chargent en WebP. Leurs liens et la visionneuse ouvrent toujours l’original PNG ou JPEG.
- Lisibilité contrôlée sur écran haute densité (texte de console Cisco, tableau de bord GLPI sur mobile).
- Un second passage du script ne recrée aucune vignette. axe-core et le contrôle des 456 références internes restent sans erreur.

Ces contrôles automatiques ne remplacent pas un audit d’accessibilité manuel complet.

## Aperçus

### Accueil sur ordinateur

![Accueil sur ordinateur](review/accueil-ordinateur.jpg)

### Présentation des réalisations

![Présentation des réalisations](review/realisations-ordinateur.jpg)

### Accueil dans une fenêtre mobile

![Accueil dans une fenêtre de 390 pixels](review/accueil-mobile.jpg)

## Publication

L’ajout du CV au dépôt public et la mise en ligne de la refonte ont été explicitement autorisés le 3 décembre 2026. La version est préparée sur la branche `refonte-portfolio` pour fusion vers `main`, puis déploiement par GitHub Pages. Les sources Word et Excel ne sont pas destinées aux visiteurs. Le succès de la publication doit être confirmé par le déploiement associé au commit de fusion et le contrôle du site public.
