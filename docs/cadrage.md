# 1. Cadrage métier et compréhension des données

> Périmètre : 8 fichiers CSV **synthétiques et fictifs** fournis pour le test (janvier 2025 – décembre 2026). Les chiffres cités ici proviennent de l'audit des fichiers bruts (`data/raw/`) et ne constituent pas des statistiques officielles sur le Togo.

---

## 1.1 Problématique

La mise en ligne de services publics ne garantit pas leur adoption effective. Le Togo AI Lab veut savoir :

> **Les services publics numériques sont-ils réellement utilisés et menés à leur terme dans des délais satisfaisants, et où se situent les freins — par service, canal, territoire, support ou connectivité — sur lesquels agir en priorité ?**

Cette question se décompose en trois axes :

1. **Adoption** : volumes, canaux utilisés, évolution dans le temps, couverture territoriale.
2. **Qualité de service** : aboutissement des démarches, rejets, abandons, respect des délais cibles, efficacité du support.
3. **Expérience et leviers** : satisfaction des usagers, rôle de la connectivité, portée et conversion des campagnes de sensibilisation.

## 1.2 Destinataires du tableau de bord

| Destinataire | Besoin principal | Vue principale | Fréquence |
|---|---|---|---|
| Cabinet / direction du ministère de la Transformation numérique | Vision d'ensemble, alertes, arbitrages | Vue exécutive | Mensuelle |
| Togo AI Lab (pilotage du programme) | Suivi des KPI, priorisation des actions | Toutes les vues | Mensuelle |
| Responsables de services numériques | Performance de leur service : rejets, abandons, délais | Adoption et transactions, Qualité de service | Hebdomadaire / mensuelle |
| Responsables des structures publiques | Activité et délais de leur structure | Qualité de service | Mensuelle |
| Équipe support / relation usager | Volumes de tickets, catégories, délais de résolution | Qualité de service | Hebdomadaire |
| Autorités territoriales (préfectures, communes) | Disparités d'usage et de connectivité | Expérience et territoires | Trimestrielle |
| Équipe communication | Portée, conversion et coût des campagnes | Sensibilisation | Par campagne |

## 1.3 Questions métier

Chaque question est reliée aux sources qui permettent d'y répondre et aux KPI associés (détaillés en étape 6).

| # | Question métier | Sources | KPI / indicateurs | Réserves anticipées |
|---|---|---|---|---|
| Q1 | Quels services et canaux concentrent les transactions, et comment l'usage évolue-t-il dans le temps ? | transactions, catalogue | Volume mensuel, part des canaux numériques autonomes | Décembre 2026 incomplet |
| Q2 | Quels services, structures ou territoires présentent des taux élevés de rejet, d'abandon ou de dépassement du délai cible ? | transactions, catalogue, structures, référentiel | Taux d'aboutissement, de rejet, d'abandon, de respect du délai cible | Délai manquant sur ~25 % des transactions non terminées |
| Q3 | Quelles difficultés génèrent le plus de tickets, et en combien de temps sont-elles résolues ? | tickets, catalogue | Volume par catégorie, taux de résolution, délai médian | Unité du délai à corriger (jours et non heures) |
| Q4 | La satisfaction diffère-t-elle selon le service, le territoire ou la tranche d'âge ? | enquête, catalogue, référentiel | CSAT, taux de recommandation | Enquête non reliée aux transactions ; effectifs faibles par commune |
| Q5 | La connectivité est-elle associée à des différences d'usage du numérique ? | transactions, connectivité, référentiel | Transactions pour 1 000 habitants, part des canaux numériques par tranche de connectivité | Association ≠ causalité ; années de mesure hétérogènes |
| Q6 | Les campagnes ont-elles une portée et une conversion différentes selon le canal, le thème et le territoire, et à quel coût ? | campagnes, référentiel | Taux d'interaction, taux de conversion, coût par inscription | Aucune attribution d'effet possible sur l'adoption |
| Q7 | Les structures publiques ont-elles les capacités (agents, postes numériques, statut) adaptées à leur activité ? | structures, transactions | Transactions par agent / par poste, performance selon le statut | 1 structure « En travaux » traite pourtant 72 transactions |

## 1.4 Inventaire des sources

Lecture : séparateur `;`, encodage UTF-8 avec BOM. « Clé unique » = l'identifiant de ligne est-il unique dans le fichier brut ?

| Fichier | Lignes | Col. | Granularité vérifiée | Clé | Clé unique | Clés étrangères | Période |
|---|---:|---:|---|---|---|---|---|
| transactions_usagers | 4 218 | 12 | 1 transaction soumise | transaction_id | ❌ 18 doublons (16 exacts) | service_id, commune_id, structure_id, usager_id | 2025-01-01 → 2026-12-01 |
| catalogue_services_numeriques | 12 | 8 | 1 service | service_id | ✅ | — | lancements 2021-01 → 2025-02 |
| structures_publiques | 50 | 8 | 1 structure | structure_id | ✅ | commune_id | mises en service 2019-01 → 2024-12 |
| referentiel_territorial | 100 | 7 | 1 commune | commune_id | ✅ | — | — |
| couverture_connectivite | 100 | 6 | 1 commune (une seule année de mesure par commune : 2024, 2025 ou 2026) | commune_id | ✅ | commune_id | mesures 2024 → 2026 |
| tickets_assistance | 1 450 | 11 | 1 ticket | ticket_id | ✅ | service_id, commune_id | 2025-01-01 → 2026-12-01 |
| enquete_satisfaction | 1 250 | 10 | 1 réponse | reponse_id | ✅ | service_id, commune_id, usager_id | 2025-01-01 → 2026-11-30 |
| campagnes_sensibilisation | 90 | 10 | 1 campagne rattachée à une commune | campagne_id | ✅ | commune_id | 2025-01-06 → 2026-11-27 |

**Types principaux**

| Fichier | Dates | Numériques | Catégorielles |
|---|---|---|---|
| transactions | date_soumission | delai_traitement_jours, montant_paye_fcfa, tentatives_soumission | canal (5 → 4 après harmonisation), statut_transaction (5 → 4), assistance_requise |
| catalogue | date_lancement | delai_cible_jours (1 à 7 j) | domaine (8), type_service (8), disponible_mobile, niveau_priorite (3) |
| structures | date_mise_service | effectif_total, postes_numeriques | type_structure (4), statut (3) |
| référentiel | — | population_estimee, taux_urbanisation_pct, distance_lome_km | commune (100), prefecture (26), region (5) |
| connectivité | annee_mesure | couverture_4g_pct, couverture_internet_fixe_pct, debit_median_mbps, indice_accessibilite_numerique | — |
| tickets | date_ouverture, date_cloture | delai_resolution_heures, note_resolution (1-5) | categorie_ticket (8 → 7), priorite (5), statut_ticket (4), canal_reception (4) |
| enquête | date_reponse | facilite_utilisation, satisfaction_globale (échelle 1-5) | recommanderait_service (4 → 3), commentaire_court (5), tranche_age (5) |
| campagnes | date_debut | budget_fcfa, personnes_touchees, interactions, clics_ou_inscriptions | theme (5), canal_diffusion (5), organisateur (4) |

## 1.5 Schéma des sources et relations envisageables

```mermaid
erDiagram
    CATALOGUE_SERVICES ||--o{ TRANSACTIONS : "service_id"
    CATALOGUE_SERVICES ||--o{ TICKETS : "service_id"
    CATALOGUE_SERVICES ||--o{ ENQUETE : "service_id"
    STRUCTURES ||--o{ TRANSACTIONS : "structure_id"
    REFERENTIEL_TERRITORIAL ||--o{ TRANSACTIONS : "commune_id (usager)"
    REFERENTIEL_TERRITORIAL ||--o{ TICKETS : "commune_id"
    REFERENTIEL_TERRITORIAL ||--o{ ENQUETE : "commune_id"
    REFERENTIEL_TERRITORIAL ||--o{ CAMPAGNES : "commune_id"
    REFERENTIEL_TERRITORIAL ||--o{ STRUCTURES : "commune_id (implantation)"
    REFERENTIEL_TERRITORIAL ||--|| CONNECTIVITE : "commune_id"
```

**Relations vérifiées sur les données brutes**

| Relation | Cardinalité | Résultat du contrôle | Utilisable ? |
|---|---|---|---|
| transactions → catalogue (service_id) | N:1 | 0 orphelin | ✅ |
| transactions → structures (structure_id) | N:1 | 0 orphelin, 50 structures toutes actives | ✅ |
| transactions → référentiel (commune_id) | N:1 | 0 orphelin, 30 communes manquantes | ✅ (membre « Non renseigné ») |
| tickets → catalogue | N:1 | 0 orphelin | ✅ |
| tickets → référentiel | N:1 | 5 tickets en `COMMUNE_INCONNUE` | ✅ (membre « Non renseigné ») |
| enquête → catalogue / référentiel | N:1 | 0 orphelin, 22 communes manquantes | ✅ |
| campagnes → référentiel | N:1 | 0 orphelin, 62 communes couvertes sur 100 | ✅ |
| structures → référentiel | N:1 | 0 orphelin, 1 structure par commune, 50 communes | ✅ |
| référentiel ↔ connectivité | 1:1 | 100 = 100, aucune ligne dupliquée | ✅ |

## 1.6 Limites et rapprochements non fiables

| Rapprochement | Pourquoi il n'est pas fiable | Conséquence pour l'analyse |
|---|---|---|
| **Enquête ↔ transactions** (via usager_id) | 829 usagers sont communs, mais sur 181 réponses retrouvées par (usager, service), **1 seule** a la même commune. Par ailleurs, 1 237 des 1 252 usagers ayant plusieurs transactions apparaissent dans **plusieurs communes**. `usager_id` n'identifie donc pas un usager de manière stable. | Aucune jointure au niveau individuel. Satisfaction et performance comparées uniquement par service, région ou mois. |
| **Tickets ↔ transactions** | Aucune clé commune (pas de transaction_id dans les tickets). | Comparaison agrégée uniquement : tickets pour 100 transactions par service et par mois. |
| **Commune de la transaction ↔ commune de la structure** | Elles coïncident sur 37 transactions sur 4 218 : `commune_id` d'une transaction désigne le lieu de l'usager, pas celui du guichet. | Analyse territoriale par commune de l'usager ; analyse par structure séparée, sans territorialiser son activité. |
| **Connectivité ↔ usage dans le temps** | Une seule mesure par commune, à une année qui varie (2024 : 38, 2025 : 37, 2026 : 25). | Pas d'évolution de la connectivité ; comparaison entre communes avec réserve ; association transversale uniquement. |
| **Campagnes ↔ adoption** | Pas de groupe témoin, 62 communes ciblées, transactions non rattachées à une campagne. | Indicateurs de campagne descriptifs (portée, conversion, coût). Aucun effet causal attribué. |
| **Distance à Lomé** | Les 3 communes de la préfecture du Golfe (Lomé) sont à plus de 470 km de Lomé. | Variable écartée. |
| **Satisfaction par commune** | 6 à 21 réponses par commune. | Analyse au niveau de la région (181 à 294 réponses). |
| **Représentativité de l'enquête** | Mode de collecte inconnu, échantillon non aléatoire probable. | Résultats présentés comme ceux des répondants, pas de l'ensemble des usagers. |

## 1.7 Principaux points de vigilance qualité (détaillés à l'étape 2)

- Transactions : doublons, libellés non harmonisés (`web`, `Terminee`), délais négatifs, tentatives nulles, transactions SVC07 antérieures au lancement du service, montants payés sur des transactions non terminées, mois de décembre 2026 incomplet.
- Tickets : délai annoncé en heures mais égal au nombre de jours entre ouverture et clôture, valeur sentinelle −5, catégories en doublon, priorité `Urgente` non documentée.
- Enquête : notes hors échelle (7 et 0), modalités de recommandation à harmoniser.
- Campagnes : valeur sentinelle −100 sur les personnes touchées, budgets manquants.
- Structures : une structure « En travaux » enregistre 72 transactions ; 10 structures ont plus de postes numériques que d'agents.
