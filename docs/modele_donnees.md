# Modèle de données

Le modèle est une constellation d'étoiles. Quatre tables de faits, chacune à son propre niveau de détail, partagent les mêmes tables de dimensions.
Les tables sont dans data/processed et le script src/modele.py vérifie le modèle. Il écrit aussi la table calendrier.

## Tables

| Table | Rôle | Une ligne correspond à | Clé | Lignes |
|---|---|---|---|---:|
| transactions | fait | une transaction | transaction_id | 4 200 |
| tickets | fait | un ticket d'assistance | ticket_id | 1 450 |
| enquete | fait | une réponse à l'enquête | reponse_id | 1 250 |
| campagnes | fait | une campagne | campagne_id | 90 |
| services | dimension | un service | service_id | 12 |
| communes | dimension | une commune | commune_id | 100 |
| structures | dimension | une structure | structure_id | 50 |
| calendrier | dimension | un mois | mois | 24 |

## Liens

Chaque lien va d'une table de faits vers une dimension. Plusieurs lignes de faits pointent vers une seule ligne de dimension.

| Table de faits | Clé | Dimension | Cardinalité |
|---|---|---|---|
| transactions | service_id | services | N vers 1 |
| transactions | commune_id | communes | N vers 1 |
| transactions | structure_id | structures | N vers 1 |
| transactions | mois | calendrier | N vers 1 |
| tickets | service_id | services | N vers 1 |
| tickets | commune_id | communes | N vers 1 |
| tickets | mois | calendrier | N vers 1 |
| enquete | service_id | services | N vers 1 |
| enquete | commune_id | communes | N vers 1 |
| enquete | mois | calendrier | N vers 1 |
| campagnes | commune_id | communes | N vers 1 |
| campagnes | mois | calendrier | N vers 1 |

La table structures a aussi une commune_id. Elle sert seulement à situer la structure et pas à ranger les transactions par territoire.

## Choix

La table communes regroupe le référentiel et la connectivité. Les deux fichiers ont une ligne par commune, la jointure est donc 1 à 1 et n'ajoute aucune ligne.
La commune d'une transaction est celle de l'usager. Elle ne correspond à la commune de la structure que pour 37 transactions sur 4 200. Les analyses par territoire utilisent donc la commune de la transaction.
Le temps passe par la colonne mois, reliée au calendrier. Décembre 2026 est marqué incomplet et sort des tendances.
Les communes vides (28 transactions, 5 tickets et 22 réponses) restent dans les totaux sous « Non renseigné ».

## Ce que le modèle ne permet pas

Aucune jointure directe entre deux tables de faits n'est faite. L'usager_id n'est pas fiable, les tickets n'ont pas de numéro de transaction et les campagnes ne visent pas de service précis.
Pour croiser deux sources, chacune est d'abord agrégée sur une dimension commune, puis les deux résultats sont rapprochés. Les transactions, tickets et réponses se croisent par service, par mois ou par région. Les campagnes ne se croisent que par commune ou par mois.
Par exemple, le nombre de tickets pour 100 transactions d'un service se calcule en divisant le total des tickets du service par le total de ses transactions.

## Contrôles contre le double comptage

Le script src/modele.py fait 34 contrôles et les enregistre dans outputs/modele/controles_modele.csv. Tous sont bons.

| Contrôle | Nombre | Résultat |
|---|---:|---|
| clé primaire unique dans chaque table | 8 | aucun doublon |
| clé étrangère absente de sa dimension | 12 | aucune clé inconnue |
| nombre de lignes identique avant et après chaque jointure | 12 | aucune ligne ajoutée |
| somme par service et par région égale au total | 2 | totaux identiques |

Le taux de clés vides est dans outputs/modele/orphelins.csv. Il ne dépasse pas 1,8 % (commune de l'enquête).

## Réserves

La connectivité a été mesurée en 2024, 2025 ou 2026 selon la commune. Son lien avec l'usage se lit par commune et reste une association.
L'enquête compte environ 12 réponses par commune. La satisfaction se lit donc par région ou par service.
Rapprocher les campagnes de l'usage d'une commune reste descriptif, faute de groupe de comparaison.
