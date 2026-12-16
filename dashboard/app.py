import pandas as pd
import plotly.express as px
import streamlit as st

from calculs import charger, filtrer, kpi, taux_par, campagnes_valides, rapport

st.set_page_config(page_title="Services publics numériques, Togo AI Lab", layout="wide")

# palette claire, vert principal, citron en second, rouge pour les alertes
FOND = "#F4F5F4"
FOND_CARTE = "#FFFFFF"
BORDURE = "#E6E8E6"
PRINCIPAL = "#1DB954"
ACCENT = "#111111"
SECONDAIRE = "#1DB954"
CLAIR = "#C6E14B"
ALERTE = "#E5484D"
TEXTE = "#111111"
GRIS = "#8A8F8C"
VUES = ["Vue exécutive", "Adoption", "Qualité de service", "Expérience et territoires", "Campagnes", "Recommandations", "Méthodologie"]

# mise en forme générale, les doubles accolades sont nécessaires dans une f-string
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], div[data-testid="stMarkdownContainer"] {{ font-family: 'Inter', sans-serif; }}
.block-container {{ padding: 1rem 2.25rem 3rem; max-width: 100%; }}
header[data-testid="stHeader"] {{ background: transparent; height: 0; }}
div[data-testid="stToolbar"], div[data-testid="stDecoration"] {{ display: none; }}
.bandeau {{ background: {FOND_CARTE}; border: 1px solid {BORDURE}; border-radius: 14px; padding: 0.9rem 1.4rem; margin-bottom: 0.8rem; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }}
.bandeau .surtitre {{ color: {GRIS}; font-size: 0.72rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }}
.bandeau h1 {{ color: {TEXTE}; font-size: 1.5rem; font-weight: 700; margin: 0.2rem 0; padding: 0; }}
.bandeau .periode {{ color: {GRIS}; font-size: 0.8rem; }}
div[data-testid="stButtonGroup"] button {{ background: transparent !important; border: none !important; border-bottom: 2px solid transparent !important; border-radius: 0 !important; }}
div[data-testid="stButtonGroup"] button p {{ color: {GRIS} !important; font-weight: 500; }}
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] {{ border-bottom: 2px solid {TEXTE} !important; }}
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] p {{ color: {TEXTE} !important; font-weight: 600; }}
.carte {{ background: {FOND_CARTE}; border: 1px solid {BORDURE}; border-radius: 14px; padding: 0.9rem 1.1rem; margin-bottom: 0.8rem; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }}
.carte .libelle {{ color: {GRIS}; font-size: 0.7rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }}
.carte .valeur {{ color: {TEXTE}; font-size: 1.5rem; font-weight: 700; margin: 0.2rem 0; }}
.carte .effectif {{ color: {GRIS}; font-size: 0.72rem; }}
.carte .jauge {{ background: {BORDURE}; height: 6px; border-radius: 3px; margin: 0.4rem 0; }}
.carte .jauge div {{ background: {PRINCIPAL}; height: 6px; border-radius: 3px; }}
.constat {{ background: {FOND_CARTE}; border: 1px solid {BORDURE}; border-radius: 10px; padding: 0.6rem 1rem; margin-bottom: 1.2rem; font-size: 0.85rem; }}
.precision {{ background: #FAFAFA; border: 1px solid {BORDURE}; border-radius: 10px; padding: 0.6rem 1rem; margin-top: 1rem; font-size: 0.82rem; color: #444; }}
.priorite {{ background: {FOND_CARTE}; border: 1px solid {BORDURE}; border-radius: 14px; padding: 0.9rem 1.2rem; margin-bottom: 0.8rem; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }}
.priorite p {{ font-size: 0.86rem; margin: 0.2rem 0; }}
.pied {{ color: {GRIS}; font-size: 0.75rem; border-top: 1px solid {BORDURE}; margin-top: 2rem; padding-top: 0.6rem; }}
</style>""", unsafe_allow_html=True)


# les tables sont lues une seule fois puis gardées en mémoire
@st.cache_data
def donnees():
    return charger()


# format français, espace pour les milliers et virgule pour les décimales
def nombre(valeur, decimales=1, unite=""):
    if valeur is None or pd.isna(valeur):
        return "n.d."
    return f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",") + unite


# carte KPI, une jauge verte s'affiche sous les taux
def carte(zone, libelle, valeur, effectif, pourcentage=None):
    jauge = ""
    if pourcentage is not None and not pd.isna(pourcentage):
        jauge = f'<div class="jauge"><div style="width:{min(pourcentage, 100):.0f}%"></div></div>'
    zone.markdown(f"""<div class="carte"><div class="libelle">{libelle}</div><div class="valeur">{valeur}</div>
{jauge}<div class="effectif">{effectif}</div></div>""", unsafe_allow_html=True)


# chaque graphique est suivi de son constat
def graphique(fig, constat, hauteur=380, zone=st):
    # fond transparent pour que le graphique prenne la couleur de la page
    fig.update_layout(height=hauteur, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      legend_title_text="", bargap=0.45, font=dict(family="Inter, sans-serif", color=TEXTE), title_font=dict(color=TEXTE, size=15))
    fig.update_xaxes(gridcolor="#F0F1F0", zerolinecolor=BORDURE, linecolor=BORDURE)
    fig.update_yaxes(gridcolor="#F0F1F0", zerolinecolor=BORDURE, linecolor=BORDURE)
    zone.plotly_chart(fig, width="stretch")
    zone.markdown(f'<div class="constat"><strong>Constat.</strong> {constat}</div>', unsafe_allow_html=True)


# encadré de fin de vue avec la limite principale et la source
def precision(texte, source):
    st.markdown(f'<div class="precision"><strong>Précision.</strong> {texte}<br><strong>Source.</strong> {source}</div>', unsafe_allow_html=True)


def telecharger(df, nom, libelle):
    # points-virgules et UTF-8 avec BOM pour une ouverture directe dans Excel
    st.download_button(libelle, df.to_csv(sep=";", index=False).encode("utf-8-sig"), file_name=nom, mime="text/csv", icon=":material/download:")


# chargement des données
tables = donnees()
tous_les_mois = tables["calendrier"]["mois"].tolist()

# filtres, changer de version remet tous les filtres à leur valeur par défaut
st.sidebar.markdown(f"<b style='color:{GRIS};font-size:0.75rem'>TOGO AI LAB</b><br><b style='color:{TEXTE};font-size:1.2rem'>Services publics numériques</b>", unsafe_allow_html=True)
version = st.session_state.get("version_filtres", 0)
debut, fin = st.sidebar.select_slider("Période", options=tous_les_mois, value=(tous_les_mois[0], tous_les_mois[-1]), key=f"periode_{version}")
regions = st.sidebar.multiselect("Région", sorted(tables["transactions"]["region"].unique()), placeholder="Toutes", key=f"regions_{version}")
services = st.sidebar.multiselect("Service", sorted(tables["services"]["nom_service"]), placeholder="Tous", key=f"services_{version}")
canaux = st.sidebar.multiselect("Canal de soumission", sorted(tables["transactions"]["canal"].unique()), placeholder="Tous", key=f"canaux_{version}")
if st.sidebar.button("Réinitialiser les filtres", icon=":material/refresh:", width="stretch"):
    st.session_state["version_filtres"] = version + 1
    st.rerun()
st.sidebar.caption("Décembre 2026 est incomplet. Il compte dans les totaux mais pas dans les courbes.")

# les filtres sont appliqués à toutes les tables en une fois
mois = tous_les_mois[tous_les_mois.index(debut): tous_les_mois.index(fin) + 1]
f = filtrer(tables, mois, regions, services, canaux)
transactions, tickets, enquete, campagnes, communes = f["transactions"], f["tickets"], f["enquete"], f["campagnes"], f["communes"]

# en-tête de la page
st.markdown(f"""<div class="bandeau"><div class="surtitre">Togo AI Lab · Services publics numériques</div>
<h1>Tableau de bord</h1><div class="periode">Période {debut} à {fin} · données fictives, à ne pas présenter comme des statistiques officielles</div></div>""", unsafe_allow_html=True)

# seule la vue choisie est calculée
vue = st.segmented_control("Vue", VUES, default=VUES[0], label_visibility="collapsed") or VUES[0]

if len(transactions) == 0 and vue not in ["Recommandations", "Méthodologie"]:
    st.warning("Aucune transaction ne correspond aux filtres choisis.")
    st.stop()


# 1. vue exécutive, les huit KPI et les alertes
if vue == "Vue exécutive":
    valeurs = kpi(f)
    # unité, nombre de décimales et effectif affiché sous chaque KPI
    formats = {
        "Part des canaux numériques": (" %", 1, "transactions"),
        "Transactions pour 100 000 habitants": ("", 1, "transactions"),
        "Taux d'aboutissement": (" %", 1, "transactions"),
        "Respect du délai cible": (" %", 1, "démarches terminées avec délai"),
        "Tickets pour 100 transactions": ("", 1, "tickets"),
        "Délai médian de résolution": (" jours", 0, "tickets clôturés"),
        "Taux de satisfaction": (" %", 1, "réponses valides"),
        "Taux de conversion des campagnes": (" %", 1, "campagnes"),
    }
    colonnes = st.columns(4) + st.columns(4)
    for i, (nom, (valeur, n)) in enumerate(valeurs.items()):
        unite, decimales, base = formats[nom]
        carte(colonnes[i], nom, nombre(valeur, decimales, unite), f"n = {nombre(n, 0)} {base}", valeur if unite == " %" else None)

    par_mois = transactions[transactions["mois_complet"]].groupby("mois").size().reset_index(name="transactions")
    fig = px.area(par_mois, x="mois", y="transactions", markers=True, color_discrete_sequence=[PRINCIPAL],
                  title=f"Transactions par mois, mois complets, n = {nombre(par_mois['transactions'].sum(), 0)}")
    fig.update_yaxes(rangemode="tozero")
    graphique(fig, f"En moyenne {nombre(par_mois['transactions'].mean(), 0)} transactions par mois, sans tendance nette.")

    # un groupe est signalé si tout son intervalle de confiance est hors du taux global
    st.subheader("Alertes")
    alertes = []
    for df, groupe, colonne, indicateur in [
        (transactions, "structure_id", "est_terminee", "Aboutissement"),
        (transactions, "structure_id", "est_rejetee", "Rejet"),
        (transactions, "nom_service", "est_abandonnee", "Abandon"),
        (enquete, "region", "est_satisfait", "Satisfaction"),
    ]:
        resultat, taux_global = taux_par(df, groupe, colonne)
        for _, ligne in resultat[resultat["ecart"] != ""].iterrows():
            alertes.append({"Groupe": ligne[groupe], "Indicateur": indicateur, "Taux": nombre(ligne["taux"], 1, " %"),
                            "Taux global": nombre(taux_global, 1, " %"), "Écart": ligne["ecart"], "n": int(ligne["n"])})
    if alertes:
        alertes = pd.DataFrame(alertes)
        st.dataframe(alertes, hide_index=True, width="stretch")
        telecharger(alertes, "alertes.csv", "Télécharger les alertes")
    else:
        st.info("Aucun groupe nettement hors norme avec les filtres choisis.")
    precision("Une alerte est levée quand tout l'intervalle de confiance à 95 % d'un groupe est au-dessus ou en dessous du taux global, "
              "sur au moins 30 cas. Elle invite à regarder de plus près, elle ne prouve pas une cause.",
              "tables nettoyées de data/processed, formules de docs/fiches_kpi.md.")


# 2. adoption, usage du numérique et répartition par service
elif vue == "Adoption":
    gauche, droite = st.columns(2)
    # le dernier trimestre 2026 est incomplet, on le retire
    complets = transactions[transactions["mois_complet"] & (transactions["trimestre"] != "2026-T4")]
    par_trimestre = complets.groupby("trimestre")["canal_numerique"].mean().mul(100).reset_index(name="part")
    fig = px.area(par_trimestre, x="trimestre", y="part", markers=True, color_discrete_sequence=[PRINCIPAL],
                  title=f"Part des canaux numériques par trimestre (%), n = {nombre(len(complets), 0)}")
    fig.update_yaxes(range=[0, 100], title="%")
    graphique(fig, f"La part du numérique reste entre {nombre(par_trimestre['part'].min(), 0)} et {nombre(par_trimestre['part'].max(), 0, ' %')}. "
              "Elle est forte mais ne progresse pas.", zone=gauche)

    par_service = transactions.groupby("nom_service").size().reset_index(name="transactions").sort_values("transactions")
    fig = px.bar(par_service, x="transactions", y="nom_service", orientation="h", color_discrete_sequence=[PRINCIPAL],
                 title=f"Transactions par service, n = {nombre(len(transactions), 0)}")
    fig.update_yaxes(title="")
    graphique(fig, f"L'usage est réparti entre les services, de {par_service['transactions'].min()} à {par_service['transactions'].max()} transactions.", zone=droite)

    telecharger(transactions.drop(columns=["nom_service"]), "transactions_filtrees.csv", "Télécharger les transactions filtrées")
    precision("Les canaux numériques sont le Web, le Mobile et l'USSD. La commune d'une transaction est celle de l'usager.",
              "transactions_usagers.")


# 3. qualité de service, délais, structures et assistance
elif vue == "Qualité de service":
    terminees = transactions[transactions["est_terminee"] & transactions["delai_traitement_jours"].notna()]
    # délai cible et délai médian réel de chaque service
    delais = terminees.groupby("nom_service").agg(cible=("delai_cible_jours", "first"), reel=("delai_traitement_jours", "median")).reset_index().sort_values("cible")
    delais = delais.rename(columns={"cible": "délai cible", "reel": "délai médian réel"})
    fig = px.bar(delais, x=["délai cible", "délai médian réel"], y="nom_service", orientation="h", barmode="group",
                 color_discrete_sequence=[CLAIR, PRINCIPAL], title=f"Délai cible et délai réel par service (jours), n = {nombre(len(terminees), 0)}")
    fig.update_xaxes(title="jours")
    fig.update_yaxes(title="")
    respect = kpi(f)["Respect du délai cible"][0]
    graphique(fig, f"Le délai réel est d'environ {nombre(terminees['delai_traitement_jours'].median(), 0)} jours partout, quelle que soit la cible. "
              f"Seules {nombre(respect, 0)} % des démarches respectent leur délai, ce sont les cibles à un jour qui sont hors d'atteinte.", 450)

    structures, taux_global = taux_par(transactions, "structure_id", "est_terminee")
    # les dix structures les plus faibles, en orange celles nettement sous la moyenne
    structures = structures.sort_values("taux").head(10).sort_values("taux", ascending=False)
    structures["groupe"] = structures["ecart"].map({"en dessous": "nettement en dessous"}).fillna("dans la norme")
    fig = px.bar(structures, x="taux", y="structure_id", orientation="h", color="groupe", text_auto=".1f",
                 color_discrete_map={"nettement en dessous": ALERTE, "dans la norme": SECONDAIRE}, hover_data=["n", "ic_bas", "ic_haut"],
                 title=f"Les dix structures qui terminent le moins de démarches (%), moyenne {nombre(taux_global, 1, ' %')}")
    fig.add_vline(x=taux_global, line_dash="dot", line_color=ACCENT)
    fig.update_xaxes(title="%")
    fig.update_yaxes(title="")
    faibles = structures[structures["ecart"] == "en dessous"]["structure_id"].tolist()
    texte = f"En orange, les structures nettement en dessous de la moyenne, {', '.join(faibles)}." if faibles else "Aucune structure n'est nettement en dessous de la moyenne."
    graphique(fig, texte, 420)

    # la priorité Urgente est laissée de côté, elle ne compte que 4 tickets
    ordre = ["Critique", "Haute", "Moyenne", "Faible"]
    clotures = tickets[tickets["est_cloture"] & tickets["priorite"].isin(ordre)]
    medianes = clotures.groupby("priorite")["delai_resolution_jours"].median().reindex(ordre).reset_index()
    fig = px.bar(medianes, x="priorite", y="delai_resolution_jours", color_discrete_sequence=[PRINCIPAL], text_auto=".0f",
                 title=f"Délai médian de résolution des tickets par priorité (jours), n = {nombre(len(clotures), 0)}")
    fig.update_xaxes(title="")
    fig.update_yaxes(title="jours")
    graphique(fig, "Un ticket critique attend presque autant qu'un ticket faible. La priorité n'est pas appliquée en pratique.")
    precision("Le respect du délai ne porte que sur les démarches terminées dont le délai est connu. Le délai des tickets est recalculé "
              "à partir des dates, les tickets en attente sont exclus. Le filtre de canal ne s'applique pas aux tickets.",
              "transactions_usagers, catalogue des services, tickets_assistance.")


# 4. expérience et territoires, satisfaction et connectivité
elif vue == "Expérience et territoires":
    gauche, droite = st.columns(2)
    resultat, taux_global = taux_par(enquete, "region", "est_satisfait")
    resultat = resultat[resultat["region"] != "Non renseigné"].sort_values("taux")
    fig = px.bar(resultat, x="taux", y="region", orientation="h", text_auto=".1f", color_discrete_sequence=[SECONDAIRE],
                 hover_data=["n", "ic_bas", "ic_haut"], title=f"Usagers satisfaits par région (%), n = {nombre(resultat['n'].sum(), 0)}")
    fig.add_vline(x=taux_global, line_dash="dot", line_color=ACCENT)
    fig.update_xaxes(title="%")
    fig.update_yaxes(title="")
    hauts = resultat[resultat["ecart"] == "au-dessus"]["region"].tolist()
    texte = f"{nombre(taux_global, 0)} % des usagers sont satisfaits. " + (f"{', '.join(hauts)} se détache nettement au-dessus." if hauts else "Aucune région ne se détache nettement.")
    graphique(fig, texte, zone=gauche)

    # une ligne par commune pour comparer connectivité et assistance
    par_commune = communes.set_index("commune_id")[["commune", "region", "indice_accessibilite_numerique"]].copy()
    par_commune["transactions"] = transactions.groupby("commune_id").size()
    par_commune["tickets"] = tickets.groupby("commune_id").size().reindex(par_commune.index).fillna(0)
    par_commune = par_commune[par_commune["transactions"] > 0]
    par_commune["tickets_pour_100"] = 100 * par_commune["tickets"] / par_commune["transactions"]
    fig = px.scatter(par_commune, x="indice_accessibilite_numerique", y="tickets_pour_100", hover_name="commune", color_discrete_sequence=[PRINCIPAL],
                     title=f"Connectivité et tickets pour 100 transactions, {len(par_commune)} communes")
    fig.update_xaxes(title="indice d'accessibilité numérique")
    fig.update_yaxes(title="tickets pour 100 transactions")
    # corrélation de Spearman, moins sensible aux valeurs extrêmes
    rho = par_commune["indice_accessibilite_numerique"].corr(par_commune["tickets_pour_100"], method="spearman")
    graphique(fig, f"Les communes mieux connectées ont un peu moins de tickets (corrélation de {nombre(rho, 2)}), mais pas plus d'usage.", zone=droite)

    # chaque taux est recalculé à partir des sommes de la région
    lignes = []
    for region, groupe in transactions[transactions["region"] != "Non renseigné"].groupby("region"):
        enquete_region = enquete[enquete["region"] == region]
        lignes.append({
            "Région": region,
            "Transactions": len(groupe),
            "Part numérique": nombre(rapport(groupe["canal_numerique"].sum(), len(groupe)), 1, " %"),
            "Terminées": nombre(rapport(groupe["est_terminee"].sum(), len(groupe)), 1, " %"),
            "Tickets pour 100": nombre(rapport((tickets["region"] == region).sum(), len(groupe))),
            "Satisfaits": nombre(rapport((enquete_region["est_satisfait"] == True).sum(), enquete_region["est_satisfait"].notna().sum()), 1, " %"),
        })
    synthese = pd.DataFrame(lignes)
    st.subheader("Synthèse par région")
    st.dataframe(synthese, hide_index=True, width="stretch")
    telecharger(synthese, "synthese_regions.csv", "Télécharger la synthèse par région")
    precision("Un usager est satisfait s'il note 4 ou 5 sur 5. L'enquête n'est pas un tirage au hasard et compte environ 12 réponses par commune. "
              "La connectivité a été mesurée une seule fois par commune, en 2024, 2025 ou 2026.",
              "enquete_satisfaction, couverture_connectivite, tickets_assistance, transactions_usagers.")


# 5. campagnes de sensibilisation
elif vue == "Campagnes":
    if services or canaux:
        st.info("Les campagnes n'ont ni service ni canal de soumission, ces deux filtres ne s'appliquent pas ici.")
    valides = campagnes_valides(campagnes)
    if len(valides) == 0:
        st.warning("Aucune campagne valide ne correspond aux filtres choisis.")
        st.stop()
    colonnes = st.columns(4)
    carte(colonnes[0], "Campagnes valides", nombre(len(valides), 0), f"{len(campagnes) - len(valides)} exclue(s)")
    carte(colonnes[1], "Personnes touchées", nombre(valides["personnes_touchees"].sum(), 0), "campagnes valides")
    carte(colonnes[2], "Conversion", nombre(rapport(valides["clics_ou_inscriptions"].sum(), valides["personnes_touchees"].sum()), 1, " %"), "inscriptions / personnes touchées")
    carte(colonnes[3], "Coût par inscription", nombre(rapport(valides["budget_fcfa"].sum(), valides["clics_ou_inscriptions"].sum(), 1), 0, " FCFA"), "budget / inscriptions")

    # taux calculés sur les sommes de chaque canal, pas en moyenne des campagnes
    sommes = valides.groupby("canal_diffusion")[["budget_fcfa", "personnes_touchees", "clics_ou_inscriptions"]].sum()
    sommes["conversion"] = 100 * sommes["clics_ou_inscriptions"] / sommes["personnes_touchees"]
    sommes["cout"] = sommes["budget_fcfa"] / sommes["clics_ou_inscriptions"]
    sommes = sommes.reset_index()
    gauche, droite = st.columns(2)
    fig = px.bar(sommes.sort_values("conversion"), x="conversion", y="canal_diffusion", orientation="h", color_discrete_sequence=[SECONDAIRE],
                 text_auto=".1f", title="Conversion par canal de diffusion (%)")
    fig.update_yaxes(title="")
    graphique(fig, "Les canaux convertissent tous entre 7 et 9 % environ.", zone=gauche)
    fig = px.bar(sommes.sort_values("cout"), x="cout", y="canal_diffusion", orientation="h", color_discrete_sequence=[PRINCIPAL],
                 text_auto=",.0f", title="Coût par inscription par canal de diffusion (FCFA)")
    fig.update_yaxes(title="")
    cher = sommes.sort_values("cout").iloc[-1]
    graphique(fig, f"{cher['canal_diffusion']} est le canal le plus cher, {nombre(cher['cout'], 0)} FCFA par inscription.", zone=droite)

    themes = valides.groupby("theme")[["personnes_touchees", "clics_ou_inscriptions"]].sum()
    themes["conversion"] = 100 * themes["clics_ou_inscriptions"] / themes["personnes_touchees"]
    themes = themes.reset_index().sort_values("conversion")
    fig = px.bar(themes, x="conversion", y="theme", orientation="h", color_discrete_sequence=[PRINCIPAL], text_auto=".1f",
                 title="Conversion par thème (%)")
    fig.update_yaxes(title="")
    graphique(fig, f"Le thème {themes.iloc[-1]['theme']} convertit le mieux. On ne peut pas en déduire un effet sur l'usage, faute de groupe témoin.", 320)
    precision("Conversion et coût sont calculés à partir des sommes. Les campagnes sans budget ou sans nombre de personnes touchées valide sont exclues.",
              "campagnes_sensibilisation.")


# 6. recommandations, les cinq priorités de la feuille de route
elif vue == "Recommandations":
    st.markdown("Cinq priorités, de la plus urgente à la moins urgente, tirées des analyses de toute la période. Les cibles sont des propositions à valider.")
    priorites = [
        ("Revoir les délais cibles", "direction du numérique et services",
         "Tous les dossiers sont traités en quatre jours environ, alors que quatre services promettent un jour.",
         "Fixer des cibles réalistes et accélérer d'abord les paiements et la prise de rendez-vous.", "60 % dans le délai"),
        ("Créer une file d'urgence pour l'assistance", "équipe d'assistance",
         "Un ticket critique attend vingt jours, comme un ticket faible.",
         "Traiter à part les tickets critiques et suivre leur délai chaque mois.", "tickets critiques en 3 jours"),
        ("Appuyer les structures STR014 et STR035", "tutelle des deux structures",
         "Elles terminent à peine une démarche sur deux, contre 65,6 % en moyenne.",
         "Analyser leurs rejets et abandons, puis renforcer le personnel.", "65 % de démarches terminées"),
        ("Simplifier les parcours", "équipes des services",
         "Seuls 43 % des usagers sont satisfaits et la facilité d'utilisation est le facteur le plus lié à la satisfaction.",
         "Commencer par la prise de rendez-vous et les paiements, en testant avec des usagers.", "50 % de satisfaits"),
        ("Réorienter la sensibilisation", "équipe communication",
         "L'accompagnement convertit le mieux et la radio coûte le plus cher.",
         "Privilégier l'accompagnement de proximité, réduire la radio et prévoir des communes témoins.", "10 % de conversion"),
    ]
    # une carte par priorité
    for i, (titre, pilote, base, action, cible) in enumerate(priorites, 1):
        st.markdown(f"""<div class="priorite"><b style="color:{TEXTE}">Priorité {i} · {titre}</b>
<p style="color:#8A8F8C">Pilote · {pilote}</p><p><b>Constat.</b> {base}</p><p><b>Action.</b> {action}</p><p><b>Cible proposée.</b> {cible}</p></div>""",
                    unsafe_allow_html=True)
    precision("Ces recommandations s'appuient sur des associations observées dans des données fictives, pas sur des causes prouvées.",
              "notebooks/analyses.ipynb.")


# 7. méthodologie, formules, corrections et limites
elif vue == "Méthodologie":
    st.subheader("Les huit indicateurs")
    st.markdown("""| Indicateur | Formule |
|---|---|
| Part des canaux numériques | transactions Web, Mobile ou USSD / transactions |
| Transactions pour 100 000 habitants | transactions / population × 100 000 |
| Taux d'aboutissement | transactions terminées / transactions |
| Respect du délai cible | terminées dans le délai / terminées dont le délai est connu |
| Tickets pour 100 transactions | tickets / transactions × 100 |
| Délai médian de résolution | médiane des jours entre ouverture et clôture |
| Taux de satisfaction | réponses notées 4 ou 5 / réponses valides |
| Taux de conversion des campagnes | inscriptions / personnes touchées |""")
    st.subheader("Corrections")
    st.markdown("""1. 18 lignes en double retirées des transactions, de 4 218 à 4 200.
2. Libellés harmonisés pour les canaux, statuts, catégories et réponses.
3. Délais négatifs, notes hors échelle et personnes touchées négatives mis à vide et signalés.
4. Délai des tickets recalculé à partir des dates, car la colonne en heures contient des jours.
5. Les 34 étapes sont dans docs/journal_transformations.csv, les fichiers bruts sont intacts.""")
    st.subheader("Limites")
    st.markdown("""1. Les données sont fictives.
2. L'enquête ne peut pas être reliée aux transactions, l'identifiant usager n'étant pas fiable.
3. La commune d'une transaction est celle de l'usager, pas celle de la structure.
4. La connectivité a été mesurée une fois par commune, à des années différentes.
5. Décembre 2026 est incomplet.
6. Les liens observés sont des associations et non des causes.""")
    st.subheader("Reproduire")
    st.code("python src/nettoyage.py\npython src/modele.py\npython src/kpi.py\nstreamlit run dashboard/app.py", language="bash")
    precision("Chaque taux est le rapport de deux sommes, jamais une moyenne de taux.", "docs/fiches_kpi.md et docs/modele_donnees.md.")

# pied de page commun à toutes les vues
st.markdown('<div class="pied">Togo AI Lab · Test Data Analyst 2026 · réalisé par NEKE Manuella Yayra Adjogan · données fictives</div>', unsafe_allow_html=True)
