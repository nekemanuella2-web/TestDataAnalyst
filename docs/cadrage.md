# Cadrage métier

Les données utilisées sont synthétiques et fictives. Elles couvrent la période de janvier 2025 à décembre 2026 et ne représentent pas des statistiques officielles du Togo.

## La problématique

Mettre un service public en ligne ne suffit pas pour qu'il soit utilisé. Le Togo AI Lab veut savoir si les services numériques sont vraiment adoptés, si les démarches aboutissent dans les délais prévus, et où se trouvent les blocages.

La question à laquelle ce travail doit répondre est donc la suivante : les services publics numériques sont-ils utilisés et menés à leur terme dans de bonnes conditions, et sur quels services, canaux ou territoires faut-il agir en priorité ?

J'ai découpé cette question en trois volets : l'adoption des services, la qualité du service rendu, et l'expérience des usagers avec les leviers qui peuvent l'améliorer (connectivité, assistance, campagnes de sensibilisation).

## À qui s'adresse le tableau de bord

Le premier public est la direction du ministère et l'équipe du Togo AI Lab. Ils ont besoin d'une vue d'ensemble chaque mois, avec les points d'alerte, pour décider où agir.

Le deuxième public regroupe les responsables de services et de structures publiques. Ils suivent leurs propres chiffres : rejets, abandons, délais de traitement.

Viennent ensuite l'équipe d'assistance aux usagers, qui suit les tickets, les autorités locales, qui s'intéressent aux écarts entre territoires, et l'équipe communication, qui évalue ses campagnes.

## Les questions métier

1. Quels services et quels canaux concentrent les transactions, et comment l'usage évolue-t-il dans le temps ?
2. Quels services, structures ou territoires ont des taux élevés de rejet, d'abandon ou de retard par rapport au délai cible ?
3. Quels types de difficultés génèrent le plus de tickets d'assistance, et en combien de temps sont-ils résolus ?
4. La satisfaction des usagers change-t-elle selon le service, la région ou l'âge ?
5. Les communes mieux connectées utilisent-elles davantage les services numériques ?
6. Les campagnes de sensibilisation touchent-elles et convertissent-elles différemment selon le canal et le territoire, et à quel coût ?
7. Les structures publiques ont-elles les moyens (agents, postes informatiques) adaptés à leur activité ?

## Inventaire des sources

Tous les fichiers utilisent le point-virgule comme séparateur et sont encodés en UTF-8 avec BOM.

| Fichier | Lignes | Colonnes | Une ligne correspond à | Clé | Période |
|---|---:|---:|---|---|---|
| transactions_usagers | 4 218 | 12 | une transaction | transaction_id | janv. 2025 à déc. 2026 |
| catalogue_services_numeriques | 12 | 8 | un service | service_id | lancés entre 2021 et 2025 |
| structures_publiques | 50 | 8 | une structure | structure_id | mises en service entre 2019 et 2024 |
| referentiel_territorial | 100 | 7 | une commune | commune_id | sans date |
| couverture_connectivite | 100 | 6 | une commune | commune_id | mesures de 2024 à 2026 |
| tickets_assistance | 1 450 | 11 | un ticket | ticket_id | janv. 2025 à déc. 2026 |
| enquete_satisfaction | 1 250 | 10 | une réponse | reponse_id | janv. 2025 à nov. 2026 |
| campagnes_sensibilisation | 90 | 10 | une campagne | campagne_id | janv. 2025 à nov. 2026 |

La clé des transactions n'est pas unique : 18 identifiants apparaissent deux fois, dont 16 lignes strictement identiques. Toutes les autres clés sont uniques.

## Comment les fichiers se relient

Trois fichiers servent de référence : le catalogue des services, les structures et le référentiel des communes. Les quatre autres décrivent des événements (transactions, tickets, réponses à l'enquête, campagnes) et se rattachent à ces références.

Les transactions se relient au catalogue par service_id, aux structures par structure_id et aux communes par commune_id. Les tickets et les réponses à l'enquête se relient au catalogue et aux communes. Les campagnes se relient aux communes. La connectivité correspond exactement au référentiel, avec une ligne par commune.

J'ai vérifié chacune de ces relations. Aucun identifiant de service ou de structure n'est inconnu. Côté communes, il manque l'information sur 30 transactions et 22 réponses à l'enquête, et 5 tickets portent la valeur « COMMUNE_INCONNUE ». Ces lignes seront gardées et classées comme « non renseigné ».

## Ce qu'on ne peut pas relier de façon fiable

Les réponses à l'enquête ne peuvent pas être reliées aux transactions. L'identifiant usager existe dans les deux fichiers, mais il n'est pas stable : la plupart des usagers qui ont plusieurs transactions apparaissent dans des communes différentes. Sur 181 réponses qui correspondent à une transaction du même usager pour le même service, une seule a la même commune. Je comparerai donc la satisfaction et la performance par service ou par région, jamais usager par usager.

Les tickets ne contiennent pas de numéro de transaction. On ne peut les rapprocher des transactions que de manière globale, par service et par mois.

La commune d'une transaction n'est presque jamais celle de la structure qui l'a traitée (37 cas sur 4 218). Elle correspond donc au lieu de l'usager. L'analyse par territoire se fera sur cette base, et l'analyse des structures sera faite à part.

La connectivité n'a été mesurée qu'une fois par commune, et pas la même année partout. On ne peut donc pas suivre son évolution, et les comparaisons entre communes restent approximatives.

Les campagnes ne peuvent pas être reliées à une hausse d'usage. Il n'y a pas de groupe de comparaison et les transactions ne mentionnent aucune campagne. Je me limiterai à décrire leur portée, leur taux de conversion et leur coût.

La distance à Lomé n'est pas utilisable : les communes de la préfecture du Golfe, qui correspond à Lomé, sont indiquées à plus de 470 km.

Enfin, l'enquête compte entre 6 et 21 réponses par commune. C'est trop peu pour comparer les communes entre elles, donc la satisfaction sera analysée par région.

## Les points de qualité à traiter

Les transactions contiennent des doublons, des libellés écrits de deux façons (« web » et « Web », « Terminee » et « Terminée »), quelques délais négatifs, des transactions sans aucune tentative, des transactions sur un service avant sa date de lancement, et un mois de décembre 2026 incomplet.

Dans les tickets, le délai de résolution est annoncé en heures mais correspond en réalité au nombre de jours entre l'ouverture et la clôture. Il y a aussi une valeur impossible (moins 5) et deux catégories qui désignent la même chose.

Dans l'enquête, quelques notes sortent de l'échelle de 1 à 5.

Dans les campagnes, trois lignes indiquent moins 100 personnes touchées et trois budgets sont manquants.

Côté structures, une structure déclarée en travaux enregistre pourtant 72 transactions.

Tous ces points seront traités et documentés à l'étape de nettoyage.
