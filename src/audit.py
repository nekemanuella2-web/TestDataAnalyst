"""Audit des 8 fichiers bruts.

Le script lit data/raw sans rien modifier et écrit trois tables dans outputs/audit
inventaire_sources.csv    taille, granularité, clé et période de chaque fichier
profilage_variables.csv   type, valeurs manquantes, modalités, min et max de chaque variable
controles_qualite.csv     chaque règle de qualité testée et le nombre de lignes en écart

Lancement depuis la racine du projet
    python src/audit.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs" / "audit"

# granularité attendue, clé et colonne de date de chaque fichier
SOURCES = {
    "transactions_usagers": ("une transaction", "transaction_id", "date_soumission"),
    "catalogue_services_numeriques": ("un service", "service_id", "date_lancement"),
    "structures_publiques": ("une structure", "structure_id", "date_mise_service"),
    "referentiel_territorial": ("une commune", "commune_id", None),
    "couverture_connectivite": ("une commune, une seule année de mesure", "commune_id", None),
    "tickets_assistance": ("un ticket", "ticket_id", "date_ouverture"),
    "enquete_satisfaction": ("une réponse", "reponse_id", "date_reponse"),
    "campagnes_sensibilisation": ("une campagne", "campagne_id", "date_debut"),
}


def charger(nom, **kw):
    # séparateur point-virgule et UTF-8 avec BOM, comme indiqué dans le LISEZ-MOI
    return pd.read_csv(RAW / f"{nom}.csv", sep=";", encoding="utf-8-sig", **kw)


def inventaire(dfs):
    lignes = []
    for nom, (granularite, cle, col_date) in SOURCES.items():
        d = dfs[nom]
        lignes.append({
            "fichier": f"{nom}.csv",
            "lignes": len(d),
            "colonnes": d.shape[1],
            "granularite": granularite,
            "cle": cle,
            "cle_unique": d[cle].is_unique,
            "doublons_exacts": int(d.duplicated().sum()),
            "doublons_cle": int(d[cle].duplicated().sum()),
            "date_min": d[col_date].min() if col_date else "",
            "date_max": d[col_date].max() if col_date else "",
        })
    return pd.DataFrame(lignes)


def profilage(dfs_texte):
    lignes = []
    for nom, d in dfs_texte.items():
        for col in d.columns:
            s = d[col]
            num = pd.to_numeric(s, errors="coerce")
            est_num = s.notna().any() and num.notna().sum() == s.notna().sum()
            est_date = not est_num and s.dropna().str.fullmatch(r"\d{4}-\d{2}-\d{2}").all()
            n_distinct = s.nunique()
            lignes.append({
                "fichier": nom,
                "variable": col,
                "type": "numérique" if est_num else "date" if est_date else "texte",
                "n": len(s),
                "manquants": int(s.isna().sum()),
                "taux_manquants_pct": round(100 * s.isna().mean(), 2),
                "distinct": n_distinct,
                "min": num.min() if est_num else s.min(),
                "max": num.max() if est_num else s.max(),
                "modalites": " | ".join(sorted(s.dropna().unique())) if n_distinct <= 15 else "",
            })
    return pd.DataFrame(lignes)


def controles(d):
    tx = d["transactions_usagers"]
    cat = d["catalogue_services_numeriques"]
    st = d["structures_publiques"]
    ref = d["referentiel_territorial"]
    con = d["couverture_connectivite"]
    tk = d["tickets_assistance"]
    enq = d["enquete_satisfaction"]
    cmp_ = d["campagnes_sensibilisation"]

    communes = set(ref.commune_id)
    termine = tx.statut_transaction.isin(["Terminée", "Terminee"])
    ouverture = pd.to_datetime(tk.date_ouverture)
    cloture = pd.to_datetime(tk.date_cloture)
    jours_entre_dates = (cloture - ouverture).dt.days
    tx_cat = tx.merge(cat[["service_id", "date_lancement"]], on="service_id", how="left")
    tx_st = tx.merge(st[["structure_id", "commune_id", "statut"]], on="structure_id",
                     how="left", suffixes=("", "_structure"))

    regles = [
        # transactions
        ("transactions", "doublons exacts", tx.duplicated().sum(),
         "lignes strictement identiques"),
        ("transactions", "même transaction_id avec un contenu différent",
         (tx.transaction_id.duplicated(keep=False) & ~tx.duplicated(keep=False)).sum(),
         "une des deux versions n'a pas de commune"),
        ("transactions", "doublons métier (usager, service, date, canal)",
         tx.drop_duplicates().duplicated(["usager_id", "service_id", "date_soumission", "canal"]).sum(),
         "possibles resoumissions, à signaler sans supprimer"),
        ("transactions", "canal écrit 'web' au lieu de 'Web'", (tx.canal == "web").sum(), ""),
        ("transactions", "statut écrit 'Terminee' au lieu de 'Terminée'",
         (tx.statut_transaction == "Terminee").sum(), ""),
        ("transactions", "commune manquante", tx.commune_id.isna().sum(), ""),
        ("transactions", "délai manquant sur transaction terminée",
         (termine & tx.delai_traitement_jours.isna()).sum(), ""),
        ("transactions", "délai manquant sur transaction non terminée",
         (~termine & tx.delai_traitement_jours.isna()).sum(),
         "environ un quart des rejets, abandons et en cours"),
        ("transactions", "délai négatif", (tx.delai_traitement_jours < 0).sum(), ""),
        ("transactions", "aucune tentative de soumission", (tx.tentatives_soumission == 0).sum(),
         "une transaction suppose au moins une soumission"),
        ("transactions", "soumission avant le lancement du service",
         (tx_cat.date_soumission < tx_cat.date_lancement).sum(), "service SVC07"),
        ("transactions", "montant payé sur une transaction non terminée",
         ((tx.montant_paye_fcfa > 0) & ~termine).sum(), "paiement en amont possible"),
        ("transactions", "commune de la transaction différente de celle de la structure",
         (tx_st.commune_id != tx_st.commune_id_structure).sum(),
         "la commune est celle de l'usager"),
        ("transactions", "transaction traitée par une structure en travaux",
         (tx_st.statut == "En travaux").sum(), ""),
        ("transactions", "transactions de décembre 2026, mois incomplet",
         (tx.date_soumission >= "2026-12-01").sum(), "données arrêtées au 1er décembre"),
        ("transactions", "service, structure ou commune inconnus",
         (~tx.service_id.isin(cat.service_id)).sum()
         + (~tx.structure_id.isin(st.structure_id)).sum()
         + (~tx.commune_id.dropna().isin(communes)).sum(), ""),
        # structures
        ("structures", "plus de postes numériques que d'agents",
         (st.postes_numeriques > st.effectif_total).sum(), "possible mais à signaler"),
        ("structures", "commune inconnue", (~st.commune_id.isin(communes)).sum(), ""),
        # référentiel et connectivité
        ("referentiel", "commune du Golfe (Lomé) à plus de 50 km de Lomé",
         ((ref.prefecture == "Golfe") & (ref.distance_lome_km > 50)).sum(),
         "distance jugée non fiable"),
        ("connectivite", "couverture 4G manquante", con.couverture_4g_pct.isna().sum(), ""),
        ("connectivite", "débit manquant", con.debit_median_mbps.isna().sum(), ""),
        ("connectivite", "pourcentage hors de 0 à 100",
         (~con.couverture_4g_pct.dropna().between(0, 100)).sum()
         + (~con.couverture_internet_fixe_pct.between(0, 100)).sum(), ""),
        ("connectivite", "nombre d'années de mesure différentes", con.annee_mesure.nunique(),
         "2024, 2025 et 2026"),
        # tickets
        ("tickets", "commune 'COMMUNE_INCONNUE'", (~tk.commune_id.isin(communes)).sum(), ""),
        ("tickets", "catégorie 'Connexion' en double de 'Problème de connexion'",
         (tk.categorie_ticket == "Connexion").sum(), ""),
        ("tickets", "priorité 'Urgente' en plus de 'Critique'", (tk.priorite == "Urgente").sum(), ""),
        ("tickets", "délai de résolution négatif", (tk.delai_resolution_heures < 0).sum(),
         "valeur -5"),
        ("tickets", "délai en heures égal au nombre de jours entre les dates",
         (tk.delai_resolution_heures - jours_entre_dates).between(0, 1).sum(),
         "la colonne semble être en jours"),
        ("tickets", "clôture avant ouverture", (cloture < ouverture).sum(), ""),
        ("tickets", "ticket clôturé sans date de clôture",
         (tk.statut_ticket.ne("En attente") & tk.date_cloture.isna()).sum(), ""),
        ("tickets", "ticket en attente avec date de clôture",
         (tk.statut_ticket.eq("En attente") & tk.date_cloture.notna()).sum(), ""),
        # enquête
        ("enquete", "satisfaction hors de 1 à 5", (~enq.satisfaction_globale.between(1, 5)).sum(),
         "valeur 7"),
        ("enquete", "facilité hors de 1 à 5", (~enq.facilite_utilisation.between(1, 5)).sum(),
         "valeur 0"),
        ("enquete", "recommandation 'Incertain' en plus de 'Ne sait pas'",
         (enq.recommanderait_service == "Incertain").sum(), ""),
        ("enquete", "commune manquante", enq.commune_id.isna().sum(), ""),
        # campagnes
        ("campagnes", "personnes touchées négatives", (cmp_.personnes_touchees < 0).sum(),
         "valeur -100"),
        ("campagnes", "budget manquant", cmp_.budget_fcfa.isna().sum(), ""),
        ("campagnes", "plus d'interactions que de personnes touchées",
         (cmp_.interactions > cmp_.personnes_touchees).sum(), "mêmes lignes que les -100"),
        ("campagnes", "plus d'inscriptions que d'interactions",
         (cmp_.clics_ou_inscriptions > cmp_.interactions).sum(), ""),
    ]
    return pd.DataFrame(regles, columns=["fichier", "regle", "lignes_en_ecart", "commentaire"])


def representativite_enquete(d):
    """Compare la répartition des réponses à celle des transactions, par service et par région."""
    ref = d["referentiel_territorial"][["commune_id", "region"]]
    tx = d["transactions_usagers"].drop_duplicates().merge(ref, on="commune_id", how="left")
    enq = d["enquete_satisfaction"].merge(ref, on="commune_id", how="left")
    tables = []
    for axe in ["service_id", "region"]:
        t = pd.concat({
            "part_transactions_pct": tx[axe].value_counts(normalize=True) * 100,
            "part_reponses_pct": enq[axe].value_counts(normalize=True) * 100,
        }, axis=1).round(1)
        t["ecart_points"] = (t.part_reponses_pct - t.part_transactions_pct).round(1)
        tables.append(t.rename_axis("modalite").reset_index().assign(axe=axe))
    return pd.concat(tables)[["axe", "modalite", "part_transactions_pct", "part_reponses_pct", "ecart_points"]]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dfs = {nom: charger(nom) for nom in SOURCES}
    dfs_texte = {nom: charger(nom, dtype=str) for nom in SOURCES}

    sorties = {
        "inventaire_sources": inventaire(dfs),
        "profilage_variables": profilage(dfs_texte),
        "controles_qualite": controles(dfs),
        "representativite_enquete": representativite_enquete(dfs),
    }
    for nom, table in sorties.items():
        table.to_csv(OUT / f"{nom}.csv", index=False, encoding="utf-8-sig", sep=";")

    pd.set_option("display.width", 220, "display.max_colwidth", 60, "display.max_rows", 200)
    for nom in ["inventaire_sources", "controles_qualite", "representativite_enquete"]:
        print(f"\n{nom}\n", sorties[nom].to_string(index=False))


if __name__ == "__main__":
    main()
