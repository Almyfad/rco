# Envoi des programmes par Brevo

Compte Brevo : LECTORIUM ROSICRUCIANUM GUADELOUPE (expéditeur id 1, guadeloupe@rose-croix-d-or.org).

## Correspondance programme -> liste Brevo
| Programme | Liste Brevo |
|---|---|
| Premier aspect | PremierAspect (id 62) |
| Deuxième aspect | DeuxiemeAspect (à créer par l'utilisateur dans Brevo ; les outils ne créent pas de liste) |
| Troisième aspect (ECS) | ECS (id 64) |
| Quatrième aspect | ECCLESIA 2021 (id 65) |

## Pièce jointe : méthode qui marche
Brevo prend le nom de la pièce jointe dans l'adresse du fichier, et copie le fichier chez lui à ce moment-là.
Les liens Drive finissent par « uc » (fichier sans extension) : à éviter.
1. Déposer le PDF dans `programmes/` de ce dépôt public (adresse `raw.githubusercontent.com/Almyfad/rco/main/programmes/<nom>.pdf`, nom sans accent ni espace).
2. Créer/mettre à jour le brouillon Brevo avec `attachmentUrl` = cette adresse.
3. Contrôler `attachmentFile` (doit finir par `.pdf`), envoyer un test à l'utilisateur.
4. Retirer le PDF du dépôt (Brevo garde sa copie).
Jamais d'envoi sans l'utilisateur : brouillon + test, l'utilisateur clique sur Envoyer.

## Texte du mail
« {{ contact.PRENOM | default: "Chers amis" }}, tu trouveras ci joint le programme des prochaines activités. » Objet : « Programme <période> ». Logo et bandeau or `#caa55c` comme les envois précédents.
