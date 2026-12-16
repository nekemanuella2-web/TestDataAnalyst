# Audit des données

La première partie du notebook notebooks/exploration.ipynb audite les huit fichiers bruts sans les modifier. Elle produit quatre tables dans outputs/audit, avec l'inventaire des sources, le profil de chaque variable, les contrôles de qualité et une comparaison entre l'enquête et les transactions.

## Vue d'ensemble

Toutes les clés sont uniques sauf celle des transactions, où 18 identifiants apparaissent deux fois.
Aucun service ni aucune structure n'est inconnu. Les seuls problèmes de rattachement concernent des communes manquantes ou inconnues.
Les transactions, tickets et réponses couvrent janvier 2025 à début décembre 2026. Décembre 2026 ne contient que quelques jours et sera exclu des tendances mensuelles.

## Transactions

On trouve 16 doublons exacts et 2 identifiants présents deux fois avec une version sans commune.
Les libellés ne sont pas homogènes, avec « web » à côté de « Web » et « Terminee » à côté de « Terminée ».
Il y a 4 délais négatifs, 3 transactions sans aucune tentative et 14 transactions sur le service SVC07 avant sa date de lancement.
Le délai manque pour environ un quart des transactions rejetées, abandonnées ou en cours, mais jamais pour une transaction terminée. Le respect du délai cible pourra donc être calculé correctement.
257 transactions non terminées ont un montant payé. Ce n'est pas forcément une erreur, l'usager peut payer avant la fin du traitement.
La commune d'une transaction est presque toujours différente de celle de la structure. Elle désigne donc l'usager et non le guichet.
Une structure déclarée en travaux enregistre 72 transactions.

## Tickets

Le délai de résolution est annoncé en heures, mais pour presque tous les tickets clôturés il correspond au nombre de jours entre l'ouverture et la clôture. Je le recalculerai en jours à partir des dates.
5 tickets ont un délai de moins 5, ce qui est impossible.
La catégorie « Connexion » fait doublon avec « Problème de connexion », et la priorité « Urgente » existe à côté de « Critique ».
5 tickets ont une commune inconnue. Les dates et les statuts sont cohérents entre eux.

## Enquête

7 notes de satisfaction valent 7 et 5 notes de facilité valent 0, alors que l'échelle va de 1 à 5.
« Incertain » et « Ne sait pas » désignent la même réponse.
La répartition des réponses par service et par région est très proche de celle des transactions, avec au plus 2 points d'écart. L'enquête ne semble donc pas déséquilibrée sur ces deux axes, même si on ne sait pas comment les répondants ont été choisis.

## Campagnes

3 campagnes indiquent moins 100 personnes touchées, ce qui fausse aussi le rapport entre interactions et personnes touchées.
3 budgets sont manquants. Les inscriptions ne dépassent jamais les interactions.

## Référentiels

Le catalogue des services et le référentiel des communes sont propres.
La distance à Lomé est incohérente puisque les communes du Golfe sont placées à plus de 470 km.
La connectivité a 4 valeurs manquantes et a été mesurée sur trois années différentes selon les communes.
10 structures ont plus de postes numériques que d'agents, ce qui reste possible.

## Suite

Chacun de ces points sera traité à l'étape de nettoyage, sans toucher aux fichiers bruts, et chaque correction sera notée dans le journal des transformations.
