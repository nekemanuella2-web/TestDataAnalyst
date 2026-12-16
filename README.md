# Analyse de la performance et de l'adoption des services publics numériques au Togo

Test pratique Data Analyst — Togo AI Lab (2026).

> Les données utilisées sont **synthétiques et fictives**. Elles ne constituent pas des statistiques officielles sur le Togo.

## Arborescence

```
TestDataAnalyst/
├── data/
│   ├── raw/            # 8 CSV bruts fournis — jamais modifiés
│   └── processed/      # tables nettoyées produites par les scripts
├── src/                # scripts numérotés, à exécuter dans l'ordre
├── notebooks/          # EDA et analyses commentées
├── dashboard/          # tableau de bord Streamlit (app.py)
├── docs/               # cadrage, dictionnaire, journal des transformations, modèle, fiches KPI
├── outputs/
│   ├── audit/          # inventaire, profilage, contrôles qualité
│   ├── figures/        # visualisations exportées
│   └── kpi/            # tables de KPI calculés
├── presentation/       # PowerPoint de restitution
├── note_synthese/      # note de synthèse (3 à 5 pages)
└── requirements.txt
```

## Données sources

Les 8 fichiers de `data/raw/` sont séparés par des points-virgules (`;`) et encodés en UTF-8 avec BOM : ils sont lus avec `sep=";"` et `encoding="utf-8-sig"`.

| Fichier | Contenu |
|---|---|
| transactions_usagers.csv | Transactions réalisées ou initiées par les usagers |
| catalogue_services_numeriques.csv | Catalogue des services numériques |
| structures_publiques.csv | Structures publiques |
| referentiel_territorial.csv | Référentiel territorial (communes, préfectures, régions) |
| couverture_connectivite.csv | Connectivité par commune |
| tickets_assistance.csv | Tickets d'assistance aux usagers |
| enquete_satisfaction.csv | Réponses à l'enquête de satisfaction |
| campagnes_sensibilisation.csv | Campagnes de sensibilisation |

## Prérequis

- Python 3.14 (testé avec 3.14.5)
- Dépendances listées dans `requirements.txt`

## Installation

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## Reproduction

Depuis la racine du projet, lancer d'abord le nettoyage, puis le contrôle du modèle, le calcul des KPI et enfin les notebooks d'exploration et d'analyses.

```bash
python src/nettoyage.py
python src/modele.py
python src/kpi.py
cd notebooks
jupyter nbconvert --to notebook --execute --inplace exploration.ipynb
jupyter nbconvert --to notebook --execute --inplace analyses.ipynb
```

Le nettoyage écrit les tables propres dans data/processed et le journal dans docs/journal_transformations.csv.
Le contrôle du modèle ajoute la table calendrier et écrit ses résultats dans outputs/modele.
Le calcul des KPI écrit ses tables dans outputs/kpi, les fiches sont dans docs/fiches_kpi.md.
Le notebook d'analyses écrit ses tables dans outputs/analyses et ses figures dans outputs/figures.

## Tableau de bord

Depuis la racine du projet, une fois le nettoyage et le calcul des KPI faits.

```bash
streamlit run dashboard/app.py
```

L'application s'ouvre dans le navigateur à l'adresse http://localhost:8501. Elle propose cinq vues et des filtres de période, région, service et canal.
La commande python dashboard/controle.py vérifie que, sans filtre, les KPI du tableau de bord sont égaux à ceux de outputs/kpi/kpi_global.csv.

## Présentation

```bash
python src/presentation.py
```

Le script construit presentation/restitution.pptx, sept diapositives au format 16:9, et ses figures dans presentation/figures. Tous les chiffres sont lus dans outputs/kpi, outputs/analyses et data/processed, il faut donc lancer les étapes précédentes avant.

## Livrables

_À compléter au fil des étapes._
