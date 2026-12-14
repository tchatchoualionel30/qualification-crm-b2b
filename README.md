# Qualifier une base CRM avant la revue commerciale

Sur **250 profils fictifs répartis dans 60 comptes**, 157 sont prêts à être relus. Le profil C001 obtient le meilleur score et reste exclu à cause de son opposition. Aucun envoi ni aucune collecte de données réelles.

<!-- guide-start -->
[Guide de démonstration de deux pages](docs/guide.pdf) · [Vue détaillée en HD](docs/detail.png) · [Résultats des 6 tests](docs/verification.md)

[![Revue des contacts commerciaux](docs/synthese.png)](docs/synthese.png)
<!-- guide-end -->

## Démonstration

Ouvrir `index.html` après extraction du dépôt. Le menu **20 lignes témoins** permet de vérifier rapidement les règles.

1. Lire le passage de 20 lignes à 17 profils. Les trois doublons sont visibles dans **Historique**.
2. Examiner les deux oppositions, les quatre statuts inconnus et le changement de poste. **Voir l’opposition à 10/10** affiche le calcul du score.
3. Choisir **Profils à relire** et exporter les dix profils restants. C008 et C009 portent le même alias et restent séparés. Le fichier de revue ne contient aucune adresse.

## Reproduire les résultats

Lancer `python run.py` dans le dépôt avec Python 3.10 ou plus récent. La commande régénère les données simulées, les CSV, la page et [les six tests](docs/tests.txt). Lancer seulement les tests avec `python -m unittest discover -s tests -v`.

Le [classeur Excel](Revue-CRM.xlsx) conserve la photographie de référence du 1er décembre 2026. Ses formules relisent l'onglet Profils. Il est livré séparément de la génération Python. Pour actualiser une liste dans Excel, créer un paramètre texte **Dossier** pointant sur le dépôt sans séparateur final, créer une requête vide et coller le [script Power Query](powerquery/Revue.pq) dans l'éditeur avancé. Comparer les lignes obtenues à `exports/revue.csv`. Le script M est fourni pour l'intégration. Le parcours hors ligne et le calcul Python se suffisent à eux-mêmes.

Voir le [dictionnaire et les règles de qualification](docs/dictionnaire.md). La démonstration ne traite aucune donnée patient et ne mesure aucune conversion.
