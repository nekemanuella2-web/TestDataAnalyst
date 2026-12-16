from pathlib import Path

import pandas as pd

from calculs import charger, filtrer, kpi

# sans filtre, le tableau de bord doit donner les mêmes valeurs que src/kpi.py
tables = charger()
sans_filtre = filtrer(tables, tables["calendrier"]["mois"].tolist(), [], [], [])
valeurs = kpi(sans_filtre)

fichier = Path(__file__).resolve().parent.parent / "outputs" / "kpi" / "kpi_global.csv"
reference = pd.read_csv(fichier, sep=";", encoding="utf-8-sig").set_index("indicateur")["valeur"]

ecarts = 0
for nom, (valeur, n) in valeurs.items():
    attendu = reference[nom]
    ok = abs(round(valeur, 1) - attendu) < 0.05
    ecarts += not ok
    print(nom.ljust(36), round(valeur, 1), attendu, "ok" if ok else "écart")
print()
print("écarts", ecarts)
