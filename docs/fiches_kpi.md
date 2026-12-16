# Fiches KPI

Huit indicateurs couvrent cinq dimensions, l'adoption, la qualité de service, l'assistance, l'expérience et la sensibilisation.
Ils ont été choisis parce qu'ils répondent le plus directement au problème posé, savoir si les services sont vraiment adoptés, si les démarches aboutissent dans les délais et où agir en priorité.
Ils sont calculés par src/kpi.py à partir des tables de data/processed. Les résultats sont dans outputs/kpi, sur toute la période puis par mois, service, canal et région.
Chaque taux est le rapport de deux sommes et jamais une moyenne de taux. Les données sont fictives et les valeurs ne sont pas des statistiques officielles.

## Vue d'ensemble

| # | Indicateur | Dimension | Valeur |
|---|---|---|---:|
| 1 | Part des canaux numériques | Adoption | 78,0 % |
| 2 | Transactions pour 100 000 habitants | Adoption | 42,0 |
| 3 | Taux d'aboutissement | Qualité de service | 65,6 % |
| 4 | Respect du délai cible | Qualité de service | 38,2 % |
| 5 | Tickets pour 100 transactions | Assistance | 34,5 |
| 6 | Délai médian de résolution | Assistance | 21 jours |
| 7 | Taux de satisfaction | Expérience | 43,0 % |
| 8 | Taux de conversion des campagnes | Sensibilisation | 8,3 % |

Le volume de transactions, le taux de rejet, le taux d'abandon et le coût par inscription ne sont pas retenus comme indicateurs. Le volume reste un repère dans le tableau de bord, le rejet et l'abandon sont détaillés avec l'aboutissement et le coût est donné avec la conversion.

## 1. Part des canaux numériques

| | |
|---|---|
| Objectif | Mesurer le passage des démarches vers les canaux sans guichet |
| Définition | Part des transactions soumises par Web, Mobile ou USSD |
| Formule | transactions Web, Mobile ou USSD / transactions x 100 |
| Numérateur | 3 276 |
| Dénominateur | 4 200 |
| Unité | % |
| Périmètre | toutes les transactions |
| Fréquence | mensuelle ou trimestrielle |
| Source | transactions |
| Valeur | 78,0 % |
| Limites | Le guichet assisté est le seul canal compté comme non numérique. L'USSD est un canal numérique simple, à distinguer si besoin. |

## 2. Transactions pour 100 000 habitants

| | |
|---|---|
| Objectif | Comparer l'usage entre territoires de tailles différentes |
| Définition | Transactions de la période rapportées à la population estimée |
| Formule | transactions / population estimée x 100 000 |
| Numérateur | 4 200 |
| Dénominateur | 10 000 957 habitants |
| Unité | transactions pour 100 000 habitants sur deux ans |
| Périmètre | toutes les transactions, par région ou commune |
| Fréquence | annuelle |
| Source | transactions et communes |
| Valeur | 42,0, de 36,6 en Centrale à 50,2 dans les Savanes |
| Limites | La commune est celle de l'usager. Les 28 transactions sans commune ne sont pas réparties. La population est une estimation. |

## 3. Taux d'aboutissement

| | |
|---|---|
| Objectif | Savoir quelle part des démarches va jusqu'au bout |
| Définition | Part des transactions au statut Terminée |
| Formule | transactions terminées / transactions x 100 |
| Numérateur | 2 754 |
| Dénominateur | 4 200 |
| Unité | % |
| Périmètre | toutes les transactions |
| Fréquence | mensuelle |
| Source | transactions |
| Valeur | 65,6 % |
| Détail | Sur 4 200 transactions, 11,7 % sont rejetées, 6,9 % abandonnées et 15,9 % encore en cours |
| Limites | Les 668 transactions encore en cours restent au dénominateur, ce qui baisse le taux des mois les plus récents. |

## 4. Respect du délai cible

| | |
|---|---|
| Objectif | Vérifier que les démarches abouties sont traitées dans le délai promis |
| Définition | Part des transactions terminées dont le délai de traitement ne dépasse pas le délai cible du service |
| Formule | terminées dans le délai / terminées dont le délai est connu x 100 |
| Numérateur | 1 050 |
| Dénominateur | 2 749 |
| Unité | % |
| Périmètre | transactions terminées avec un délai valide |
| Fréquence | mensuelle |
| Source | transactions et services |
| Valeur | 38,2 %, de 12,6 % (SVC12) à 83,1 % (SVC09) |
| Limites | Cinq transactions terminées sont exclues, quatre avec un délai négatif et une sans délai. Le délai réel est d'environ quatre jours pour tous les services, donc l'écart vient surtout de la cible, qui va de 1 à 7 jours. |

## 5. Tickets pour 100 transactions

| | |
|---|---|
| Objectif | Mesurer le besoin d'assistance des usagers |
| Définition | Nombre de tickets ouverts rapporté au nombre de transactions |
| Formule | tickets / transactions x 100 |
| Numérateur | 1 450 |
| Dénominateur | 4 200 |
| Unité | tickets pour 100 transactions |
| Périmètre | tous les tickets et toutes les transactions, par service, mois ou région |
| Fréquence | mensuelle |
| Source | tickets et transactions |
| Valeur | 34,5, de 28,7 (SVC09) à 40,2 (SVC12) |
| Limites | Un ticket n'est pas relié à une transaction. C'est un rapport de volumes et non la part des transactions qui ont eu un ticket. |

## 6. Délai médian de résolution

| | |
|---|---|
| Objectif | Suivre la rapidité de l'assistance |
| Définition | Médiane du nombre de jours entre l'ouverture et la clôture d'un ticket |
| Formule | médiane de (date de clôture - date d'ouverture) |
| Numérateur | sans objet |
| Dénominateur | 1 223 tickets clôturés |
| Unité | jours |
| Périmètre | tickets résolus, escaladés ou fermés sans résolution |
| Fréquence | mensuelle |
| Source | tickets |
| Valeur | 21 jours |
| Limites | La colonne d'origine dit heures mais contient des jours, le délai est donc recalculé à partir des dates. Les 227 tickets en attente n'ont pas de date de clôture et sont exclus. La priorité ne change presque pas le délai. |

## 7. Taux de satisfaction

| | |
|---|---|
| Objectif | Mesurer l'expérience des usagers |
| Définition | Part des réponses avec une satisfaction globale de 4 ou 5 sur 5 |
| Formule | réponses notées 4 ou 5 / réponses avec une note valide x 100 |
| Numérateur | 534 |
| Dénominateur | 1 243 |
| Unité | % |
| Périmètre | réponses à l'enquête avec une note entre 1 et 5 |
| Fréquence | trimestrielle |
| Source | enquete |
| Valeur | 43,0 %, et 54,1 % dans la région Maritime |
| Limites | Sept notes hors échelle sont exclues. L'enquête n'est pas un tirage au hasard et ne se relie pas aux transactions. Il y a environ 12 réponses par commune, il faut donc lire le taux par région ou par service. |

## 8. Taux de conversion des campagnes

| | |
|---|---|
| Objectif | Savoir quelle part des personnes touchées passe à l'action |
| Définition | Clics ou inscriptions rapportés aux personnes touchées |
| Formule | somme des clics ou inscriptions / somme des personnes touchées x 100 |
| Numérateur | 70 099 |
| Dénominateur | 847 149 |
| Unité | % |
| Périmètre | 84 campagnes avec un budget et un nombre de personnes touchées valides |
| Fréquence | par trimestre ou par canal de diffusion |
| Source | campagnes |
| Valeur | 8,3 %, et 11,1 % pour le thème Accompagnement usagers |
| Détail | Le coût par inscription est de 2 548 FCFA, de 2 280 FCFA sur le terrain à 3 364 FCFA à la radio |
| Limites | Six campagnes sont exclues. La colonne mélange clics et inscriptions. Une conversion ne prouve pas que la campagne a fait augmenter l'usage. |
