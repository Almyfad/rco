---
name: generer-programme-quatrieme-aspect
description: Générer le PDF « Programme Activités » du quatrième aspect (Guadeloupe) à partir des agendas Conférence Renouvellement, Week-end de Ville, Public, 1er, 2e, 3e et 4e Aspect, avec le script Python fourni.
---

# Générer le programme quatrième aspect (PDF)

Le PDF se fabrique avec `scripts/make_programme_pdf.py` : la mise en forme est dans le script, ne pas la refaire à la main. Même présentation que le programme premier aspect (A4 portrait, logo, bloc gris par mois, pastilles colorées, **aucune** colonne Desservant / Musique / Accueil / Filtre / Mois). Contexte : fiche `claude/fiche-contexte-programmes-drive.md`.

## Contenu (cumulatif)
Conférence de Renouvellement + Week end de Ville + agendas 2e, 3e et 4e Aspect.
Le Service de Temple public (agenda Public) est inclus, en vert.

## Sources (connecteur Google Calendar, `list_events`, `orderBy: startTime`, fuseau America/Puerto_Rico)
- Conférence Renouvellement : `a002f65d49120facee19fa49b955c2b18f1a59d9fafc0bd1ebeba314f7bd9ea3@group.calendar.google.com`
- Week-end de Ville : `04246cad75eac4d66e935b23937ab0a0d9df1ad223bafa44a8e18c505d9c6ad9@group.calendar.google.com`
- Public (Service de Temple public, « Service interessé », 4e mardi 19h00) : `3f13850f45b770cae161e7a4647579ff67e46faedbc863269033e72cdd9a36dd@group.calendar.google.com` — ajouter `"_cal": "Public"` aux événements
- 2e Aspect : `4533fb463a4c4adee8a98e920a74a24216006c9dff28541684339461e1a603f0@group.calendar.google.com`
- 3e Aspect : `4d2b31caa91559f124bbe485a86429663f2215439a70369b96c6e1db845f0993@group.calendar.google.com`
- 4e Aspect (Ecclesia, ex. « Convent Ecclesia ») : `fc379374e5375b8f9d1469fa779272df2de427b5f0e0491793e3cc2a76ac46d9@group.calendar.google.com` (événement test : Convent Ecclesia, 13 fév. 2027 16h00 et 14 fév. 09h00)

## Étapes
1. Période : par défaut le prochain trimestre civil, sinon celle donnée par l'utilisateur.
2. Lire chaque agenda pour la période. Écrire tous les événements dans `events.json` (champs `summary`, `start`, `end` tels que renvoyés, sans rien recopier à la main). Pour les agendas 2e et 3e Aspect, ajouter à chaque événement `"_cal": "2e Aspect"`, `"3e Aspect"` ou `"4e Aspect"`.
3. `python3 -I scripts/make_programme_pdf.py --events events.json --debut AAAA-MM-JJ --fin AAAA-MM-JJ --out "Programme Troisième aspect (ecs) T<n> <année>.pdf"`
4. Rasteriser (`pdftoppm -r 70 -png`), regarder, vérifier dates, jours et titres. Une anomalie vient de l'événement source : la signaler, ne pas corriger en silence.
5. Livrer avec SendUserFile. Rien dans le Drive sans accord.

## Règle d'or : uniquement l'agenda
Le PDF ne contient que ce qui se trouve dans les agendas (dates, heures, titres). Rien n'est ajouté ni déduit : pas d'heure inventée, pas de numéro, pas de version « T4 ». Un événement toute la journée donne une ligne par jour couvert, **sans heure** ; pour avoir une heure dans le PDF, la mettre dans l'événement de l'agenda (à proposer à l'utilisateur, jamais modifier un événement sans son accord).

## Règles du script
- Week end de Ville : pastille bleue ; une ligne par jour (samedi et dimanche), sans heure tant que l'agenda n'en a pas.
- Conférence de Renouvellement : pastille or ; une ligne par jour de l'événement, sans heure tant que l'agenda n'en a pas.
- Événements des agendas 2e / 3e / 4e Aspect : une ligne à leur date et heure avec leur titre (violet 2e, rouge brique 3e, bleu-vert 4e). Un événement « toute la journée » donne une ligne par jour, sans heure.
- `--rows rows.json` permet de saisir les lignes à la main (kinds : we_ville, conference, odyssee, public, aspect2, aspect3).

## À signaler à l'utilisateur
- Les agendas 2e Aspect et 3e Aspect étaient **vides** (2024-2028) lors de la création : le PDF d'essai ne contient donc que CR, Week end de Ville et Service de Temple public. Aucun PDF de référence 2e/3e aspect n'a été trouvé : les couleurs violet / rouge brique sont un choix provisoire.
- Nouvelle page automatique avec le même en-tête si la période dépasse une page.

## Filigrane
Une rose grise à contour doré (opacité 15 %, A4, `assets/rose-filigrane.png`) est dessinée automatiquement en fond de chaque page par le script. Ne pas la refaire à la main ; pour la désactiver, retirer le fichier de `assets/`.
