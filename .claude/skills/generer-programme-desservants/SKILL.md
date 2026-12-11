---
name: generer-programme-desservants
description: Générer le PDF « Programme Desservants » (Guadeloupe) : toutes les activités des agendas avec colonnes Desservant, Musique, Accueil collées au titre, plus une page « Par personne », selon les règles d'effectif et la Liste Desservants.
---

# Générer le programme des desservants (PDF)

Le PDF se fabrique avec `scripts/make_desservants_pdf.py` (mise en forme intégrée, ne pas la refaire à la main). Contexte : fiche `claude/fiche-contexte-programmes-drive.md`.

## Rendu proposé (à faire valider par l'utilisateur)
- **Page 1 : le programme.** Mêmes codes que les programmes par aspect : A4 portrait, logo, bloc gris par mois, pastille ronde avec le n° du jour, titre coloré. Trois colonnes **collées** au titre : Desservant, Musique, Accueil (pas de Filtre, pas de Mois). Toutes les activités de la Guadeloupe y figurent ; seules celles qui ont des desservants ont des noms.
- **Page(s) suivante(s) : « Par personne ».** Un bloc gris par personne, avec ses dates, l'activité et son rôle (Desservant, Musique ou Accueil) : chacun voit quand il sert.

## Règles d'effectif
- **Service de Temple public** (« Service interessé », agenda Public) : 1 desservant, 1 musique, 2 accueil.
- **Week end de Ville** : 2 desservants, 1 musique, 2 accueil.
- **Une personne ne peut pas occuper 2 postes en même temps** (le script avertit si c'est le cas).
- **Conférences de Renouvellement, Convent Ecclesia (4e Aspect) 2e/3e Aspect** : **aucun nom** (leur programme de desservants sera un autre skill). Elles apparaissent quand même, sans noms.
- Ces règles sont provisoires : l'utilisateur les complètera.

## Sources
- Agendas (connecteur Google Calendar, `list_events`, fuseau America/Puerto_Rico) : Conférence Renouvellement `a002f65d49120facee19fa49b955c2b18f1a59d9fafc0bd1ebeba314f7bd9ea3@group.calendar.google.com`, Week-end de Ville `04246cad75eac4d66e935b23937ab0a0d9df1ad223bafa44a8e18c505d9c6ad9@group.calendar.google.com`, Public `3f13850f45b770cae161e7a4647579ff67e46faedbc863269033e72cdd9a36dd@group.calendar.google.com` (`"_cal": "Public"`), 1er Aspect `07c854124b469e20a8664d830ab78ff8a73c38bfa4eab9181231b3510bc10ad4@group.calendar.google.com`, 2e Aspect `4533fb463a4c4adee8a98e920a74a24216006c9dff28541684339461e1a603f0@group.calendar.google.com` (`"_cal": "2e Aspect"`), 3e Aspect `4d2b31caa91559f124bbe485a86429663f2215439a70369b96c6e1db845f0993@group.calendar.google.com` (`"_cal": "3e Aspect"`), 4e Aspect `fc379374e5375b8f9d1469fa779272df2de427b5f0e0491793e3cc2a76ac46d9@group.calendar.google.com` (`"_cal": "4e Aspect"`). Dates, heures et titres viennent **uniquement des agendas**.
- Personnes possibles : document du projet **`claude/Liste Desservants.md`** (`project_read`). Écrire `liste.json` : `{"Week end de Ville": {"desservant": [...]}, "Service de Temple public": {"desservant": [...]}, "musique": [...], "accueil": [...]}`.
- Affectations réelles : ne sont dans aucun agenda ; elles viennent de la proposition validée par l'utilisateur (`affectations.json`) : `{"2027-01-31|Week end de Ville": {"desservant": ["Prénom A", "Prénom B"], "musique": ["Prénom C"], "accueil": ["Prénom D", "Prénom E"]}}`. Sans affectation : « A définir ». Ne jamais inventer un nom.

## Étapes
1. Période : par défaut le prochain trimestre civil.
2. Lire les 7 agendas, écrire `events.json` (champs `summary`, `start`, `end` tels que renvoyés ; `_cal` comme indiqué).
3. Relire `Liste Desservants.md`, écrire `liste.json`.
4. Proposition : `python3 -I scripts/make_desservants_pdf.py --events events.json --liste liste.json --propose proposition.json --debut AAAA-MM-JJ --fin AAAA-MM-JJ` (la personne la moins servie passe en premier, égalité = ordre de la liste, jamais deux postes pour la même personne). **Montrer la proposition à l'utilisateur, la faire valider ou corriger.**
5. PDF : `python3 -I scripts/make_desservants_pdf.py --events events.json --affectations affectations.json --debut AAAA-MM-JJ --fin AAAA-MM-JJ --out "Programme Desservants T<n> <année>.pdf"`.
6. Rasteriser (`pdftoppm -r 70 -png`), regarder les deux types de pages : dates, jours, noms, colonnes collées, aucun texte coupé. Lire les avertissements du script (poste en double, mauvais effectif).
7. Livrer avec SendUserFile. Rien dans le Drive sans accord (rangement : « Programmes / 2027 », voir `verifier-programmes-generes`, qui ne contrôle pas encore les noms : les relire).

## Règles de mise en forme
Couleurs : bleu Week end de Ville, or Conférence de Renouvellement, vert Service de Temple public, violet 2e Aspect, rouge brique 3e, bleu-vert 4e. Plusieurs personnes dans une cellule sont empilées ; la largeur s'ajuste aux noms. Ne jamais modifier un événement d'agenda sans accord.

## Filigrane
Une rose grise à contour doré (opacité 15 %, A4, `assets/rose-filigrane.png`) est dessinée automatiquement en fond de chaque page par le script. Ne pas la refaire à la main ; pour la désactiver, retirer le fichier de `assets/`.
