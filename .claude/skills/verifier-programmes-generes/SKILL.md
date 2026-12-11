---
name: verifier-programmes-generes
description: Vérifier qu'un programme PDF généré (premier à quatrième aspect, Guadeloupe) est correct : mise en forme, contenu par aspect, correspondance avec les agendas Google et avec le PDF du mail ; puis le ranger dans le Drive.
---

# Vérifier les programmes générés

À lancer après chaque génération (skills `generer-programme-premier|deuxieme|troisieme|quatrieme-aspect`) et **avant** de livrer ou de ranger un PDF. Contexte : fiche `claude/fiche-contexte-programmes-drive.md`.

## Contrôles faits par `scripts/verifier_programme.py`
1. **Mise en forme** : A4 portrait ; en-tête (« Ecole internationale de la Rose-Croix d'Or », LECTORIUM ROSICRUCIANUM GUADELOUPE, titre « Programme Activités <mois> à <mois> <année> ») ; aucun des mots Desservant, Musique, Accueil, Filtre, « Décenbre », « 2012 » (colonnes et défauts du PDF de référence qui ne doivent jamais revenir).
2. **Jours** : le jour de la semaine écrit correspond à la date réelle (année du titre).
3. **Contenu par aspect** : 1er = Week end de Ville + Service de Temple public ; 2e = + Conférence de Renouvellement + agenda 2e Aspect ; 3e = + agenda 3e Aspect ; 4e = + agenda 4e Aspect. Une activité d'un autre niveau (ex. une conférence dans le 1er aspect) est un écart.
4. **PDF contre agendas** : chaque ligne du PDF existe dans les agendas (date, heure, titre) et aucun événement de la période n'est oublié ; la couleur de la pastille correspond au type.
5. **PDF contre PDF du mail** (option `--mail-dates`) : dates des Week-ends de Ville et conférences comparées à celles du programme annuel reçu par mail.

## Étapes
1. Relire les agendas de la période exactement comme pour la génération (mêmes IDs, même `_cal`, voir le skill du générateur correspondant) et enregistrer `events.json`. Ne pas réutiliser le fichier d'une génération ancienne : relire les agendas, pour détecter un agenda modifié depuis.
2. `python3 -I scripts/verifier_programme.py --pdf "<programme>.pdf" --aspect <1-4> --events events.json`. Code retour 1 = au moins un écart.
3. Option, pour comparer au PDF du mail : repérer dans le PDF « Programme activités France <année> » (Gmail), colonne Guadeloupe, **vérifiée visuellement** (rasteriser), les dates de « We Villes » et « CR », les écrire dans `mail.json` (`{"Week end de Ville": ["2027-01-31"], "Conférence de Renouvellement": ["2027-01-23", "2027-01-24"]}`, dates du dimanche pour le Week end de Ville, samedi et dimanche pour les conférences) et ajouter `--mail-dates mail.json`. Un écart avec le mail ne se tranche pas seul : le signaler à l'utilisateur.
4. Rasteriser le PDF (`pdftoppm -r 70 -png`) et le regarder une fois : le script ne voit ni un logo manquant ni un texte coupé.
5. Rapport à l'utilisateur : nombre de contrôles OK, écarts avec leur source (agenda ou PDF) ; ne rien corriger en silence, ne jamais modifier un événement d'agenda sans accord.

## Rangement dans le Drive (choix de l'utilisateur)
Seulement si **tous les contrôles sont OK** :
1. Chercher le dossier `2027` dans « Programmes » (ID `1pOIZzK18SoIAcykVGbEBiTWIC24ynIuI`) ; s'il n'existe pas, le créer.
2. Y déposer le PDF vérifié (nom : lettres, chiffres, espaces, `. _ -`, par ex. `Programme Premier Aspect T1 2027.pdf`) avec le connecteur Drive.
3. Dire à l'utilisateur ce qui a été déposé et où. Ne jamais remplacer ni supprimer un fichier existant du Drive ; si un fichier du même nom existe, demander.
Si un contrôle échoue : ne rien déposer.

## Limites connues
- Le script lit le PDF généré par nos scripts (mise en page connue) ; un PDF fait autrement peut ne pas être lu correctement.
- Les agendas Licorne, Phénix et Poitiers ne servent pas à ce contrôle.

