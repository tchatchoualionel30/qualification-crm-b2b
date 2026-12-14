# Périmètre et règles

Le générateur emploie la graine 42 et fixe l'arrêté au 1er décembre 2026. Tous les noms sont des codes. Toutes les adresses utilisent le domaine réservé .test.

| Entrée sous data | Grain et champs |
|---|---|
| contacts.csv | Une observation par ligne. contact_id et account_id forment la clé de profil. lot distingue le témoin. alias_personne, societe, email, role, ancienne_fonction, statut_contact, source et mis_a_jour décrivent l'état reçu. |
| accounts.csv | Un compte par account_id. alias sépare les variantes par une barre verticale. La première forme est canonique. Le domaine, le pays et le segment proviennent du référentiel simulé. |
| interactions.csv | Une date d'atelier par contact concerné. Le dernier échange disponible est retenu. |
| opportunities.csv | Signal de veille par compte, date et source. La ligne la plus récente compte dans le score. |
| exclusions.csv | Clé compte et contact opposée à la date indiquée. La liste est relue juste avant l'export. |

## Rapprochement

Un rejeu de la même ligne n'ajoute rien. Une collision de contenu pour le même identifiant arrête le traitement. Une clé de profil identique conserve la version la plus récente puis le plus grand identifiant en cas d'égalité. Le journal conserve les lignes réunies et les changements de fonction. Les alias proches (SequenceMatcher à partir de 97 %) sont proposés à la lecture sans fusion.

La complétude dénombre les valeurs présentes parmi les six champs clés (compte, identifiant du profil, email, fonction, mise à jour et statut). Une mention « Inconnu » renseigne le champ mais empêche la sélection. La baisse de 99,34 % à 99,33 % s'explique par la suppression de trois lignes complètes redondantes. L'ancienneté compte tous les profils de plus de 180 jours. Le motif principal n'en retient qu'une partie quand une autre règle est prioritaire.

## Décision et score

Ordre des motifs exclusifs, du plus prioritaire au moins prioritaire, opposition, statut non validé, changement de poste, champ manquant ou domaine incohérent, puis ancienneté supérieure à 180 jours. La liste proposée ne sert qu'à une revue manuelle.

Le segment Dispositif apporte 3 points et les autres 1. Marketing et communication apportent 3 points, les achats 1 et une fonction absente 0. Un signal dans les 45 jours et une interaction dans les 30 jours apportent 2 points chacun. Le score classe les profils sans modifier l'admissibilité.

## Sorties

`exports/profils.csv` conserve le motif principal, les composantes du score, la provenance, l'action et son responsable. `journal.csv` retrace les fusions et changements de fonction. `rapprochements.csv` liste les paires à examiner. Seul `revue.csv` contient la sélection pour validation fictive.
