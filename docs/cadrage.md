# Cadrage métier

Les données sont fictives et couvrent janvier 2025 à décembre 2026.

## Problématique

Mettre un service en ligne ne veut pas dire qu'il sera utilisé. L'objectif est de savoir si les services publics numériques sont vraiment adoptés, si les démarches aboutissent dans les délais, et sur quels services ou territoires il faut agir en priorité.

## Destinataires

Le tableau de bord s'adresse d'abord à la direction du ministère et au Togo AI Lab, qui ont besoin d'une vue d'ensemble pour décider. Il sert aussi aux responsables de services et de structures pour suivre leurs délais et leurs rejets, à l'équipe d'assistance pour les tickets, et à l'équipe communication pour les campagnes.

## Questions métier

1. Quels services et canaux sont les plus utilisés, et comment l'usage évolue-t-il ?
2. Où trouve-t-on le plus de rejets, d'abandons et de retards ?
3. Quels problèmes génèrent le plus de tickets et en combien de temps sont-ils résolus ?
4. La satisfaction varie-t-elle selon le service, la région ou l'âge ?
5. Les communes mieux connectées utilisent-elles plus les services numériques ?
6. Quelles campagnes touchent et convertissent le mieux, et à quel coût ?

## Sources

| Fichier | Lignes | Une ligne correspond à | Clé |
|---|---:|---|---|
| transactions_usagers | 4 218 | une transaction | transaction_id |
| catalogue_services_numeriques | 12 | un service | service_id |
| structures_publiques | 50 | une structure | structure_id |
| referentiel_territorial | 100 | une commune | commune_id |
| couverture_connectivite | 100 | une commune | commune_id |
| tickets_assistance | 1 450 | un ticket | ticket_id |
| enquete_satisfaction | 1 250 | une réponse | reponse_id |
| campagnes_sensibilisation | 90 | une campagne | campagne_id |

Le catalogue, les structures et le référentiel des communes servent de tables de référence. Les transactions, tickets, réponses et campagnes s'y rattachent par service_id, structure_id et commune_id. J'ai vérifié ces liens et aucun identifiant de service ou de structure n'est inconnu. Quelques communes manquent ou sont inconnues, elles seront classées en « non renseigné ».

## Limites

L'identifiant usager ne permet pas de relier l'enquête aux transactions, car un même usager apparaît dans plusieurs communes. Les tickets n'ont pas de numéro de transaction. La satisfaction et les tickets seront donc comparés aux transactions par service ou par région, pas ligne par ligne.

La commune d'une transaction est celle de l'usager et non celle de la structure qui l'a traitée.

La connectivité n'a été mesurée qu'une fois par commune, à des années différentes, donc les comparaisons restent approximatives.

On ne peut pas attribuer une hausse d'usage aux campagnes, faute de groupe de comparaison.

La distance à Lomé est incohérente et ne sera pas utilisée.
