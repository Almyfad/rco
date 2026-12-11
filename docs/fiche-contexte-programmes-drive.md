# CONTEXTE AGENT : chaîne complète des programmes RCO (mail → PDF → Agenda → Drive → documents Guadeloupe)

Copie du document du projet Claude « RCO » (état du 2026-12-10). Le projet Claude reste la version de référence.

Public : agents Claude. Usage : comprendre d'où vient le programme, où le trouver, comment le recouper, et ce qu'on doit générer, sans réexplorer le Drive.
Connecteurs : Google Drive (`search_files`, `read_file_content`, `download_file_content`, `create_file`), Google Calendar, Gmail, Brevo.

## 1. Vue d'ensemble : le flux du programme

1. **Réception par mail** : le programme annuel (« Programme activités France <année> ») arrive par e-mail en PDF. C'est la source d'origine.
2. **Intégration dans Google Agenda** : l'utilisateur reporte les activités dans plusieurs calendriers (voir §3). Il doit correspondre au PDF.
3. **Génération** : uniquement les programmes de la **Guadeloupe**, du premier au quatrième aspect, en PDF produit directement par script Python (§6), **à partir des seuls agendas**.
4. **Vérification** puis **archivage dans le Drive** : après contrôle sans écart, les PDF sont déposés dans « Programmes / 2027 ».
5. **Envoi** : un brouillon de campagne Brevo par liste, avec le PDF en pièce jointe (voir `README-envoi-brevo.md`). L'utilisateur envoie lui-même.

Recoupement : en cas d'écart entre PDF et Agenda, ne pas trancher seul ; signaler l'écart à l'utilisateur.

## 2. Le PDF reçu par mail (exemple : programme 2027)

- « Programme activités France 2027 », 2 pages, 4 mois par bande. Pour chaque mois, un jour par ligne et 5 colonnes : **Centre La Licorne, Centre Le Phénix, Centre Arc Atlantique, Guadeloupe, Autres Centres**.
- Le texte extrait perd l'alignement des colonnes : vérifier visuellement (rasteriser).
- Codes : `CR n` = Conférence de Renouvellement ; `We Villes` = week-end de ville ; `JNS`, `JN` ; `CTO` ; `ECS-ECC` ; `Convent` ; `Réunion desservants EI`.
- Jours fériés et événements non-RCO (élections présidentielles 2027 : 18 avr. et 2 mai) : ne pas les créer comme activités RCO.

## 3. Google Agenda : fuseau America/Puerto_Rico = heure de Guadeloupe

| Agenda Guadeloupe (référence pour la génération) | ID |
|---|---|
| Conférence Renouvellement | `a002f65d49120facee19fa49b955c2b18f1a59d9fafc0bd1ebeba314f7bd9ea3@group.calendar.google.com` |
| Week-end de Ville | `04246cad75eac4d66e935b23937ab0a0d9df1ad223bafa44a8e18c505d9c6ad9@group.calendar.google.com` |
| Public (« Service interessé » = Service de Temple public, 4e mardi 19h00) | `3f13850f45b770cae161e7a4647579ff67e46faedbc863269033e72cdd9a36dd@group.calendar.google.com` |
| 1er Aspect | `07c854124b469e20a8664d830ab78ff8a73c38bfa4eab9181231b3510bc10ad4@group.calendar.google.com` |
| 2e Aspect (vide à ce jour) | `4533fb463a4c4adee8a98e920a74a24216006c9dff28541684339461e1a603f0@group.calendar.google.com` |
| 3e Aspect (vide à ce jour) | `4d2b31caa91559f124bbe485a86429663f2215439a70369b96c6e1db845f0993@group.calendar.google.com` |
| 4e Aspect (Ecclesia ; Convent Ecclesia de test, 13 fév. 16h00 et 14 fév. 09h00 2027) | `fc379374e5375b8f9d1469fa779272df2de427b5f0e0491793e3cc2a76ac46d9@group.calendar.google.com` |

Autres agendas : Programme Licorne, Programme Phénix, Programme Poitiers (= colonne **Arc Atlantique**), DC, Guérison (vide), Réunion RCO (vide), Famille, agenda principal.

- **Heures dans l'agenda 2027** : Conférence de Renouvellement = **samedi 16h00-17h00** et **dimanche 09h00-17h00** ; Week-end de Ville = **dimanche 09h00-17h00** (samedi 09h00 pour les 17 avr. et 1er mai).
- **Odyssée de l'âme** : les 12 occurrences de 2027 ont été supprimées de l'agenda 1er Aspect le 2026-12-10 (à la demande de l'utilisateur). Les occurrences passées sont intactes.
- Rappels uniquement sur les événements de Guadeloupe. Ne jamais modifier ou supprimer un événement sans accord de l'utilisateur.

## 4. Google Drive

- Dossier « Programmes » `1pOIZzK18SoIAcykVGbEBiTWIC24ynIuI` ; sous-dossier **2027** `1DFwcrxqtd1O3h8YcDEtz2OF4hCMJPzln` (PDF générés : Premier, Deuxieme, Troisieme, Quatrieme Aspect T1 2027, et « Programme Desservants T1 2027 proposition v2 »).
- Dossiers 2026 `1TOw-15iF7HT51RTcuXDeJdN8oD2iulo7`, 2025 `190PIamoh0AfSAh7jCdAfHSi3s7g0H87y`, model `1MK3IDGByNk4v7AiiiNxCw9fdDYBudYnL`.
- Référence de mise en forme des PDF générés : `prgramme-T4.pdf` (2026), ID `1JUvNIgvddF7sWwLVxQVsDQYs8Mq4H8Gj`.
- Le connecteur Drive ne modifie que les fichiers qu'il a créés. Ne jamais remplacer ni supprimer un fichier existant sans accord ; demander si un fichier du même nom existe.

## 5. Génération et vérification : skills du projet (`.claude/skills/`)

- `generer-programme-premier-aspect` : Week-end de Ville + Service de Temple public (Public) + 1er Aspect.
- `generer-programme-deuxieme-aspect` : + Conférence Renouvellement + 2e Aspect.
- `generer-programme-troisieme-aspect` (ECS) : + 3e Aspect.
- `generer-programme-quatrieme-aspect` : + 4e Aspect (Ecclesia).
- `generer-programme-desservants` : programme des desservants / musique / accueil (noms fournis par l'utilisateur, jamais inventés).
- `verifier-programmes-generes` : contrôle mise en forme, contenu par aspect, PDF contre agendas.

**Règle : le PDF ne contient que ce que contiennent les agendas** (dates, heures, titres). Événement toute la journée = une ligne par jour, sans heure.
Mise en forme : A4 portrait, logo et en-tête « LECTORIUM ROSICRUCIANUM GUADELOUPE », bloc gris par mois, pastille ronde avec n° du jour, titre coloré en gras. Pas de colonnes Desservant / Musique / Accueil / Filtre / Mois (sauf programme desservants).

## 6. À compléter
- Heures 2026 (série Week-End de Ville de fin 2026 à 10h00) non alignées sur 2027.
- Agendas 2e et 3e Aspect à remplir ; couleurs 2e/3e/4e à valider.
- Liste Brevo « DeuxiemeAspect » à créer par l'utilisateur.
- Programme des desservants : affectations à valider ; programme séparé pour conférences et Ecclesia.
