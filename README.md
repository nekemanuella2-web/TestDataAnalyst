# Services publics numériques au Togo

Test pratique Data Analyst, Togo AI Lab 2026.
NEKE Manuella Yayra Adjogan, décembre 2026.

Les données de ce projet sont fictives. Elles ne doivent pas être présentées comme des statistiques officielles.

## Contenu du dépôt

Les huit fichiers fournis sont dans data/raw et je ne les ai pas modifiés. Les scripts du dossier src créent les tables nettoyées dans data/processed et les résultats dans outputs. Les notebooks contiennent l'exploration des données et les analyses. Le dossier docs regroupe le cadrage, le dictionnaire des données, le journal des corrections, le modèle et les fiches KPI.

| Partie de l'énoncé | Fichiers |
|---|---|
| Cadrage | docs/cadrage.md |
| Exploration | notebooks/exploration.ipynb |
| Nettoyage | src/nettoyage.py |
| Modélisation | src/modele.py, docs/modele_donnees.md |
| KPI | src/kpi.py, docs/fiches_kpi.md |
| Analyses | notebooks/analyses.ipynb |
| Tableau de bord | dashboard/app.py |
| Présentation | presentation/restitution.pptx |
| Note de synthèse | note_synthese/note_synthese.pdf |

## Installation

J'ai utilisé Python 3.14.5. Les bibliothèques et leurs versions sont dans requirements.txt.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Sous Linux ou macOS, l'environnement s'active avec `source .venv/bin/activate`.

## Relancer les calculs

Les scripts se lancent depuis la racine du projet, dans cet ordre.

```bash
python src/nettoyage.py
python src/modele.py
python src/kpi.py
```

Ensuite les deux notebooks, depuis le dossier notebooks.

```bash
cd notebooks
jupyter nbconvert --to notebook --execute --inplace exploration.ipynb
jupyter nbconvert --to notebook --execute --inplace analyses.ipynb
```

## Tableau de bord

Il est en ligne à l'adresse https://togo-num.streamlit.app/

Pour l'ouvrir en local, après avoir relancé les calculs :

```bash
streamlit run dashboard/app.py
```

Le script dashboard/controle.py vérifie que les chiffres affichés sont les mêmes que ceux de outputs/kpi.
