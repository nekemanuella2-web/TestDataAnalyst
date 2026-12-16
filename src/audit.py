import pandas as pd

RAW = "data/raw/"
OUT = "outputs/audit/"


def lire(nom, **kw):
    return pd.read_csv(RAW + nom + ".csv", sep=";", encoding="utf-8-sig", **kw)


tx = lire("transactions_usagers")
cat = lire("catalogue_services_numeriques")
st = lire("structures_publiques")
ref = lire("referentiel_territorial")
con = lire("couverture_connectivite")
tk = lire("tickets_assistance")
enq = lire("enquete_satisfaction")
cmp = lire("campagnes_sensibilisation")

fichiers = {
    "transactions_usagers": (tx, "transaction_id", "date_soumission"),
    "catalogue_services_numeriques": (cat, "service_id", "date_lancement"),
    "structures_publiques": (st, "structure_id", "date_mise_service"),
    "referentiel_territorial": (ref, "commune_id", None),
    "couverture_connectivite": (con, "commune_id", None),
    "tickets_assistance": (tk, "ticket_id", "date_ouverture"),
    "enquete_satisfaction": (enq, "reponse_id", "date_reponse"),
    "campagnes_sensibilisation": (cmp, "campagne_id", "date_debut"),
}


# Inventaire
inventaire = []
for nom, (df, cle, col_date) in fichiers.items():
    inventaire.append({
        "fichier": nom,
        "lignes": len(df),
        "colonnes": df.shape[1],
        "cle": cle,
        "cle_unique": df[cle].is_unique,
        "doublons_exacts": df.duplicated().sum(),
        "doublons_cle": df[cle].duplicated().sum(),
        "date_min": df[col_date].min() if col_date else "",
        "date_max": df[col_date].max() if col_date else "",
    })
inventaire = pd.DataFrame(inventaire)


# Profilage
profil = []
for nom, (df, cle, col_date) in fichiers.items():
    for col in df.columns:
        s = df[col]
        nb_distinct = s.nunique()
        modalites = ""
        if nb_distinct <= 15:
            modalites = " | ".join(s.dropna().astype(str).sort_values().unique())
        profil.append({
            "fichier": nom,
            "variable": col,
            "type": str(s.dtype),
            "manquants": s.isna().sum(),
            "taux_manquants_pct": round(s.isna().mean() * 100, 2),
            "distinct": nb_distinct,
            "min": s.min(),
            "max": s.max(),
            "modalites": modalites,
        })
profil = pd.DataFrame(profil)


# Contrôles qualité
termine = tx["statut_transaction"].isin(["Terminée", "Terminee"])
tx_cat = tx.merge(cat, on="service_id")
tx_st = tx.merge(st, on="structure_id", suffixes=("", "_structure"))
ouverture = pd.to_datetime(tk["date_ouverture"])
cloture = pd.to_datetime(tk["date_cloture"])
jours = (cloture - ouverture).dt.days
ecart_delai = tk["delai_resolution_heures"] - jours

controles = [
    ("transactions", "doublons exacts", tx.duplicated().sum()),
    ("transactions", "même id avec contenu différent",
     (tx["transaction_id"].duplicated(keep=False) & ~tx.duplicated(keep=False)).sum()),
    ("transactions", "doublons métier (usager, service, date, canal)",
     tx.drop_duplicates().duplicated(["usager_id", "service_id", "date_soumission", "canal"]).sum()),
    ("transactions", "canal 'web'", (tx["canal"] == "web").sum()),
    ("transactions", "statut 'Terminee'", (tx["statut_transaction"] == "Terminee").sum()),
    ("transactions", "commune manquante", tx["commune_id"].isna().sum()),
    ("transactions", "délai manquant, terminée", (termine & tx["delai_traitement_jours"].isna()).sum()),
    ("transactions", "délai manquant, non terminée", (~termine & tx["delai_traitement_jours"].isna()).sum()),
    ("transactions", "délai négatif", (tx["delai_traitement_jours"] < 0).sum()),
    ("transactions", "zéro tentative", (tx["tentatives_soumission"] == 0).sum()),
    ("transactions", "avant lancement du service", (tx_cat["date_soumission"] < tx_cat["date_lancement"]).sum()),
    ("transactions", "montant payé, non terminée", ((tx["montant_paye_fcfa"] > 0) & ~termine).sum()),
    ("transactions", "commune différente de la structure",
     (tx_st["commune_id"] != tx_st["commune_id_structure"]).sum()),
    ("transactions", "structure en travaux", (tx_st["statut"] == "En travaux").sum()),
    ("transactions", "décembre 2026", (tx["date_soumission"] >= "2026-12-01").sum()),
    ("transactions", "service inconnu", (~tx["service_id"].isin(cat["service_id"])).sum()),
    ("transactions", "structure inconnue", (~tx["structure_id"].isin(st["structure_id"])).sum()),
    ("transactions", "commune inconnue", (~tx["commune_id"].dropna().isin(ref["commune_id"])).sum()),
    ("structures", "postes > effectif", (st["postes_numeriques"] > st["effectif_total"]).sum()),
    ("referentiel", "Golfe à plus de 50 km de Lomé",
     ((ref["prefecture"] == "Golfe") & (ref["distance_lome_km"] > 50)).sum()),
    ("connectivite", "4G manquante", con["couverture_4g_pct"].isna().sum()),
    ("connectivite", "débit manquant", con["debit_median_mbps"].isna().sum()),
    ("connectivite", "années de mesure différentes", con["annee_mesure"].nunique()),
    ("tickets", "commune inconnue", (~tk["commune_id"].isin(ref["commune_id"])).sum()),
    ("tickets", "catégorie 'Connexion'", (tk["categorie_ticket"] == "Connexion").sum()),
    ("tickets", "priorité 'Urgente'", (tk["priorite"] == "Urgente").sum()),
    ("tickets", "délai négatif", (tk["delai_resolution_heures"] < 0).sum()),
    ("tickets", "délai en heures = jours entre les dates", ((ecart_delai >= 0) & (ecart_delai < 1)).sum()),
    ("tickets", "clôture avant ouverture", (cloture < ouverture).sum()),
    ("tickets", "clôturé sans date", ((tk["statut_ticket"] != "En attente") & tk["date_cloture"].isna()).sum()),
    ("enquete", "satisfaction hors 1-5", (~enq["satisfaction_globale"].between(1, 5)).sum()),
    ("enquete", "facilité hors 1-5", (~enq["facilite_utilisation"].between(1, 5)).sum()),
    ("enquete", "réponse 'Incertain'", (enq["recommanderait_service"] == "Incertain").sum()),
    ("enquete", "commune manquante", enq["commune_id"].isna().sum()),
    ("campagnes", "personnes touchées négatives", (cmp["personnes_touchees"] < 0).sum()),
    ("campagnes", "budget manquant", cmp["budget_fcfa"].isna().sum()),
    ("campagnes", "interactions > personnes touchées", (cmp["interactions"] > cmp["personnes_touchees"]).sum()),
    ("campagnes", "inscriptions > interactions", (cmp["clics_ou_inscriptions"] > cmp["interactions"]).sum()),
]
controles = pd.DataFrame(controles, columns=["fichier", "controle", "nb_lignes"])


# Enquête comparée aux transactions
tx_region = tx.drop_duplicates().merge(ref[["commune_id", "region"]], on="commune_id")
enq_region = enq.merge(ref[["commune_id", "region"]], on="commune_id")
repres = []
for col in ["service_id", "region"]:
    part_tx = tx_region[col].value_counts(normalize=True) * 100
    part_enq = enq_region[col].value_counts(normalize=True) * 100
    t = pd.DataFrame({"part_transactions": part_tx, "part_enquete": part_enq}).round(1)
    t["ecart"] = (t["part_enquete"] - t["part_transactions"]).round(1)
    t["axe"] = col
    repres.append(t)
repres = pd.concat(repres)


inventaire.to_csv(OUT + "inventaire_sources.csv", sep=";", index=False, encoding="utf-8-sig")
profil.to_csv(OUT + "profilage_variables.csv", sep=";", index=False, encoding="utf-8-sig")
controles.to_csv(OUT + "controles_qualite.csv", sep=";", index=False, encoding="utf-8-sig")
repres.to_csv(OUT + "representativite_enquete.csv", sep=";", index_label="modalite", encoding="utf-8-sig")

print(inventaire.to_string(index=False))
print()
print(controles.to_string(index=False))
