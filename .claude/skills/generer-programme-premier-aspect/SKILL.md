---
name: generer-programme-premier-aspect
description: Générer le PDF « Programme Activités » du premier aspect (Guadeloupe) pour un trimestre, à partir des agendas Google Week-end de Ville, 1er Aspect et Public, avec le script Python fourni (mise en forme déjà enregistrée).
---

# Générer le programme premier aspect (PDF)

Le PDF se fabrique avec le script `scripts/make_programme_pdf.py` : la mise en forme est dans le script, ne pas la refaire à la main. Contexte général : fiche `claude/fiche-contexte-programmes-drive.md`.

## Sources
Trois agendas Google (connecteur Google Calendar), à lire pour la période demandée :
- **Week-end de Ville** : `04246cad75eac4d66e935b23937ab0a0d9df1ad223bafa44a8e18c505d9c6ad9@group.calendar.google.com`
- **Public** (Service de Temple public, « Service interessé », 4e mardi 19h00) : `3f13850f45b770cae161e7a4647579ff67e46faedbc863269033e72cdd9a36dd@group.calendar.google.com` — ajouter `"_cal": "Public"` à chaque événement

Les agendas doivent être à jour : si l'année n'est pas encore saisie, lancer d'abord `remplir-agendas-rco`.

## Étapes
1. Période : par défaut le prochain trimestre civil (janv-mars, avr-juin, juil-sept, oct-déc). Sinon celle que l'utilisateur donne.
2. `list_events` sur chacun des 3 agendas (`orderBy: startTime`, `pageSize` 100) pour la période.
3. Écrire dans un fichier `events.json` la liste des événements (copie des champs `summary`, `start`, `end` tels que renvoyés). Ne rien recopier à la main : passer par un fichier.
4. Lancer : `python3 -I scripts/make_programme_pdf.py --events events.json --debut AAAA-MM-JJ --fin AAAA-MM-JJ --out "Programme Premier Aspect T<n> <année>.pdf"`
5. Rasteriser la page (`pdftoppm -r 90 -png`), la regarder, vérifier dates, jours de la semaine, titres et mois. Un jour de semaine ou un mois faux = erreur dans l'événement source : le signaler, ne pas corriger en silence.
6. Livrer le PDF avec SendUserFile. Ne rien écrire dans le Drive sans accord.

## Règle d'or : uniquement l'agenda
Le PDF ne contient que ce qui se trouve dans les agendas. Rien n'est ajouté ni déduit : pas d'heure inventée, pas de numéro. Un événement toute la journée donne une ligne par jour couvert, sans heure.

## Règles de mise en forme intégrées au script
Le PDF est fait **directement** (jamais à partir du tableur ni d'un export) : **A4 portrait**, centré sur la page. Style repris du PDF de référence `prgramme-T4.pdf` (Drive, dossier 2026) mais **sans** les colonnes Desservant / Musique / Accueil / Filtre / Mois : elles ne servaient qu'au tableur, pour choisir les colonnes à imprimer selon le programme (desservants ou public). Ne jamais les ajouter.
- En-tête : logo de l'école centré (`assets/logo.png`, extrait du PDF de référence), « Ecole internationale de la Rose-Croix d'Or », « L E C T O R I U M R O S I C R U C I A N U M G U A D E L O U P E » souligné (Montserrat), titre en italique « Programme Activités <mois début> à <mois fin> <année> ».
- Un **bloc gris par mois** avec le nom du mois centré, une ligne vide entre les mois, pas de bordures.
- Chaque ligne : jour de la semaine (aligné à droite), **pastille ronde colorée** avec le n° du jour (bleu = Week end de Ville, or = Conférence de Renouvellement, vert = Service de Temple public), heure, titre de l'activité en gras de la même couleur.
- **Week end de Ville** : une ligne par jour de l'événement (samedi, dimanche), sans heure si l'agenda n'en a pas.
- Le PDF de référence écrit « Décenbre » : le script écrit « Décembre ».
- Polices : Crimson Text à la place de Garamond (non installée), Carlito pour Calibri, DejaVu Sans pour Verdana, Montserrat Regular (`assets/Montserrat-Regular.ttf`).
- Plusieurs trimestres : si les lignes dépassent la page, nouvelle page avec le même en-tête.

## Points à vérifier avec l'utilisateur
- Le programme du 1er aspect = Week end de Ville + Service de Temple public. Ne pas y mettre la Conférence de Renouvellement ni les 2e/3e aspects (autres skills).

## Filigrane
Une rose grise à contour doré (opacité 15 %, A4, `assets/rose-filigrane.png`) est dessinée automatiquement en fond de chaque page par le script. Ne pas la refaire à la main ; pour la désactiver, retirer le fichier de `assets/`.
