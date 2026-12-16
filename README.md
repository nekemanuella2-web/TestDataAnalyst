# Analyse de la performance et de l'adoption des services publics numériques au Togo

Test pratique Data Analyst, Togo AI Lab, 2026. Réalisé par NEKE Manuella Yayra Adjogan, remis le 16 décembre 2026.

> Les données utilisées sont **synthétiques et fictives**. Elles ne constituent pas des statistiques officielles sur le Togo.

## Arborescence

```
TestDataAnalyst/
├── data/
│   ├── raw/            8 CSV bruts fournis, jamais modifiés
│   └── processed/      tables nettoyées produites par les scripts
├── src/                nettoyage, modèle et KPI, à exécuter dans l'ordre
├── notebooks/          exploration et analyses commentées
├── dashboard/          tableau de bord Streamlit
├── docs/               cadrage, dictionnaire, journal, modèle, fiches KPI
├── outputs/
│   ├── audit/          inventaire, profilage, contrôles qualité
│   ├── modele/         contrôles du modèle
│   ├── kpi/            tables de KPI calculés
│   ├── analyses/       tables des analyses approfondies
│   └── figures/        visualisations exportées
├── presentation/       PowerPoint de restitution
├── note_synthese/      note de synthèse en Word et PDF
└── requirements.txt
```

## Données sources

Les 8 fichiers de data/raw sont séparés par des points-virgules et encodés en UTF-8 avec BOM. Ils sont lus avec `sep=";"` et `encoding="utf-8-sig"`.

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

## Installation

Le projet a été testé avec Python 3.14.5. Les dépendances sont listées dans requirements.txt.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux ou macOS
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

L'application s'ouvre dans le navigateur à l'adresse http://localhost:8501. Elle propose sept vues, Vue exécutive, Adoption, Qualité de service, Expérience et territoires, Campagnes, Recommandations et Méthodologie, avec des filtres de période, région, service et canal.
La commande python dashboard/controle.py vérifie que, sans filtre, les KPI du tableau de bord sont égaux à ceux de outputs/kpi/kpi_global.csv.
La version en ligne est accessible à l'adresse https://togo-num.streamlit.app/. Elle est hébergée sur Streamlit Cloud à partir de dashboard/app.py, avec les dépendances de dashboard/requirements.txt.

## Livrables

| Exigence de l'énoncé | Livrable |
|---|---|
| 4.1 Cadrage | docs/cadrage.md |
| 4.2 Exploration | notebooks/exploration.ipynb et outputs/audit |
| 4.3 Nettoyage | src/nettoyage.py, docs/journal_transformations.csv, docs/dictionnaire_donnees.csv |
| 4.4 Modélisation | src/modele.py, docs/modele_donnees.md, outputs/modele |
| 4.5 KPI | src/kpi.py, docs/fiches_kpi.md, outputs/kpi |
| 4.6 Analyses approfondies | notebooks/analyses.ipynb, outputs/analyses, outputs/figures |
| 4.7 Tableau de bord | https://togo-num.streamlit.app/, dashboard/app.py, dashboard/calculs.py, dashboard/controle.py |
| 4.8 Présentation | presentation/restitution.pptx, sept diapositives au format 16:9 |
| 5 Note de synthèse | note_synthese/note_synthese.docx et note_synthese/note_synthese.pdf |
