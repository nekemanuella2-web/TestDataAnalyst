import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from scipy import stats

SORTIE = "presentation/"
FIGURES = "presentation/figures/"
os.makedirs(FIGURES, exist_ok=True)

AUTRICE = "NEKE Manuella Yayra Adjogan"
POLICE = "Segoe UI"
TOTAL = 7

# palette des rapports Togo AI Lab
SARCELLE = RGBColor(0x0B, 0x4F, 0x4A)
SARCELLE_FONCE = RGBColor(0x07, 0x38, 0x34)
OR = RGBColor(0xF4, 0xB4, 0x00)
TURQUOISE = RGBColor(0x14, 0x87, 0x7D)
ORANGE = RGBColor(0xD9, 0x62, 0x2B)
VIOLET = RGBColor(0x7A, 0x4F, 0xA0)
ENCRE = RGBColor(0x16, 0x30, 0x2C)
GRIS = RGBColor(0x5D, 0x72, 0x6E)
BORDURE = RGBColor(0xD8, 0xE3, 0xE1)
BLANC = RGBColor(0xFF, 0xFF, 0xFF)
FOND_CLAIR = RGBColor(0xF4, 0xF7, 0xF6)

HEX_SARCELLE = "#0B4F4A"
HEX_OR = "#F4B400"
HEX_TURQUOISE = "#14877D"
HEX_ORANGE = "#D9622B"
HEX_GRIS = "#8A9A97"

plt.rcParams["font.family"] = POLICE
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.linestyle"] = "--"
plt.rcParams["grid.alpha"] = 0.4
plt.rcParams["axes.axisbelow"] = True
plt.rcParams["axes.titlelocation"] = "left"
plt.rcParams["axes.titlecolor"] = HEX_SARCELLE
plt.rcParams["axes.titleweight"] = "bold"


def lire(chemin, **options):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", **options)


def fr(valeur, decimales=1):
    # espace insécable pour qu'un nombre ne soit jamais coupé en fin de ligne
    return f"{valeur:,.{decimales}f}".replace(",", "\u00a0").replace(".", ",")


# ---------------- données ----------------
kpi_global = lire("outputs/kpi/kpi_global.csv").set_index("indicateur")
kpi = kpi_global["valeur"]
denominateur = kpi_global["denominateur"]
aboutissement = kpi["Taux d'aboutissement"]
transactions = lire("data/processed/transactions.csv")
nb_brut = len(lire("data/raw/transactions_usagers.csv"))
tickets = lire("data/processed/tickets.csv")
enquete = lire("data/processed/enquete.csv")
communes = lire("data/processed/communes.csv")
journal = lire("docs/journal_transformations.csv")
controles = lire("outputs/modele/controles_modele.csv")
delais = lire("outputs/analyses/delais_services.csv")
structures = lire("outputs/analyses/aboutissement_structures.csv").set_index("structure_id")
satisfaction = lire("outputs/analyses/satisfaction_groupes.csv", index_col=0)
conversion = lire("outputs/analyses/campagnes_conversion.csv", index_col=0)
avant_apres = lire("outputs/analyses/campagnes_avant_apres.csv")

# adoption
mois_complets = transactions[transactions["mois_complet"]]
part_annee = mois_complets.groupby("annee")["canal_numerique"].mean() * 100
p_annee = stats.chi2_contingency(pd.crosstab(mois_complets["annee"], mois_complets["canal_numerique"]))[1]
canaux = transactions["canal"].value_counts()
par_service = transactions.groupby("service_id").size()
volume_mensuel = len(mois_complets) / mois_complets["mois"].nunique()

# qualité
terminees = transactions[transactions["est_terminee"] & transactions["delai_traitement_jours"].notna()]
p_delais = stats.kruskal(*[g["delai_traitement_jours"] for _, g in terminees.groupby("service_id")]).pvalue
en_3_jours = 100 * (terminees["delai_traitement_jours"] <= 3).mean()
cibles_un_jour = delais[delais["delai_cible"] == 1]["respect_cible_pct"]
en_dessous = structures[structures["ecart"] == "en dessous"].sort_values("taux_pct")
abandon_global = 100 * transactions["est_abandonnee"].mean()
abandon_rdv = 100 * transactions[transactions["service_id"] == "SVC05"]["est_abandonnee"].mean()

# assistance et expérience
clotures = tickets[tickets["est_cloture"]]
delai_priorite = clotures.groupby("priorite")["delai_resolution_jours"].median()
en_attente = 100 * (tickets["statut_ticket"] == "En attente").mean()
regions = satisfaction[(satisfaction["dimension"] == "region") & (satisfaction.index != "Non renseigné")].sort_values("taux_pct")
rho_facilite = stats.spearmanr(enquete["facilite_utilisation"], enquete["satisfaction_globale"], nan_policy="omit").statistic

# territoires et campagnes
par_commune = communes.set_index("commune_id")
par_commune["transactions"] = transactions.groupby("commune_id").size()
par_commune["tickets"] = tickets.groupby("commune_id").size()
tranches = par_commune.groupby("tranche_connectivite")[["transactions", "tickets"]].sum().loc[["faible", "moyenne", "forte"]]
tranches["pour_100"] = 100 * tranches["tickets"] / tranches["transactions"]
themes = conversion[conversion["dimension"] == "theme"].sort_values("conversion_pct")
canaux_diffusion = conversion[conversion["dimension"] == "canal_diffusion"]
radio = canaux_diffusion.loc["Radio", "cout_par_inscription"]
variation_commune = 100 * (avant_apres["apres"].sum() / avant_apres["avant"].sum() - 1)
variation_autres = 100 * (avant_apres["apres_autres_communes"].sum() / avant_apres["avant_autres_communes"].sum() - 1)
campagnes = lire("data/processed/campagnes.csv").dropna(subset=["personnes_touchees", "budget_fcfa"])
cout_inscription = campagnes["budget_fcfa"].sum() / campagnes["clics_ou_inscriptions"].sum()
p_campagnes = stats.wilcoxon(avant_apres["apres"], avant_apres["avant"]).pvalue


# ---------------- figures ----------------
def enregistrer(fig, nom):
    chemin = FIGURES + nom + ".png"
    fig.tight_layout()
    fig.savefig(chemin, dpi=200)
    plt.close(fig)
    return chemin


# part du numérique par trimestre, dernier trimestre 2026 retiré car incomplet
trimestres = mois_complets[mois_complets["trimestre"] != "2026-T4"].groupby("trimestre")["canal_numerique"].agg(["sum", "count"])
trimestres["part"] = 100 * trimestres["sum"] / trimestres["count"]
p = trimestres["sum"] / trimestres["count"]
marge = 196 * np.sqrt(p * (1 - p) / trimestres["count"])
fig, ax = plt.subplots(figsize=(6.6, 3.5))
ax.fill_between(trimestres.index, trimestres["part"] - marge, trimestres["part"] + marge, color=HEX_TURQUOISE, alpha=0.15, label="intervalle à 95 %")
ax.plot(trimestres.index, trimestres["part"], color=HEX_SARCELLE, marker="o", linewidth=2.5, label="part des canaux numériques")
for x, y in zip(trimestres.index, trimestres["part"]):
    ax.annotate(fr(y), (x, y), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8, fontweight="bold", color=HEX_SARCELLE)
ax.set_ylim(50, 100)
ax.set_ylabel("% des transactions")
ax.set_title(f"Part des canaux numériques par trimestre, n = {fr(trimestres['count'].sum(), 0)}", fontsize=11)
ax.legend(loc="lower right", frameon=False, fontsize=8)
ax.tick_params(labelsize=8)
figure_adoption = enregistrer(fig, "adoption")

# délai cible et délai réel par service
fig, ax = plt.subplots(figsize=(6.6, 3.5))
ax.hlines(delais["nom_service"], delais["delai_cible"], delais["delai_median"], color="#CFCFCF", linewidth=2.5)
ax.scatter(delais["delai_cible"], delais["nom_service"], color=HEX_ORANGE, s=45, zorder=3, label="délai cible")
ax.scatter(delais["delai_median"], delais["nom_service"], color=HEX_SARCELLE, s=45, zorder=3, label="délai médian réel")
ax.set_xlabel("jours")
ax.set_title(f"Délai cible et délai réel par service, n = {fr(delais['n'].sum(), 0)}", fontsize=11)
ax.legend(loc="lower right", frameon=False, fontsize=8)
ax.tick_params(labelsize=8)
figure_qualite = enregistrer(fig, "delais")

# délai de résolution par priorité et satisfaction par région
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(6.6, 3.5))
ordre = ["Critique", "Haute", "Moyenne", "Faible"]
valeurs = delai_priorite[ordre]
gauche.bar(ordre, valeurs, color=[HEX_ORANGE, HEX_SARCELLE, HEX_SARCELLE, HEX_SARCELLE], width=0.6)
for x, y in zip(ordre, valeurs):
    gauche.annotate(fr(y, 0), (x, y), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=9, fontweight="bold")
gauche.set_ylabel("jours, médiane")
gauche.set_title("Délai de résolution\npar priorité", fontsize=10)
gauche.tick_params(labelsize=8)
couleurs = [HEX_SARCELLE if e == "au-dessus" else HEX_GRIS for e in regions["ecart"]]
droite.hlines(regions.index, regions["ic_bas"], regions["ic_haut"], color="#CFCFCF", linewidth=3)
droite.scatter(regions["taux_pct"], regions.index, color=couleurs, s=45, zorder=3)
droite.axvline(kpi["Taux de satisfaction"], color="black", linestyle="--", linewidth=1)
droite.set_xlabel("% de satisfaits")
droite.set_title("Satisfaction par région\navec intervalle à 95 %", fontsize=10)
droite.tick_params(labelsize=8)
figure_experience = enregistrer(fig, "assistance_satisfaction")

# tickets selon la connectivité et conversion par thème
fig, (gauche, droite) = plt.subplots(1, 2, figsize=(6.6, 3.5))
gauche.bar(tranches.index, tranches["pour_100"], color=[HEX_ORANGE, HEX_TURQUOISE, HEX_SARCELLE], width=0.6)
for x, y in zip(tranches.index, tranches["pour_100"]):
    gauche.annotate(fr(y), (x, y), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=9, fontweight="bold")
gauche.set_ylabel("tickets pour 100 transactions")
gauche.set_xlabel("connectivité de la commune")
gauche.set_title("Tickets selon\nla connectivité", fontsize=10)
gauche.tick_params(labelsize=8)
noms_courts = [nom.replace("Sensibilisation ", "Sensib. ") for nom in themes.index]
droite.barh(noms_courts, themes["conversion_pct"], color=[HEX_SARCELLE if c == themes["conversion_pct"].max() else HEX_GRIS for c in themes["conversion_pct"]], height=0.6)
for y, x in enumerate(themes["conversion_pct"]):
    droite.annotate(fr(x), (x, y), textcoords="offset points", xytext=(4, -3), fontsize=8, fontweight="bold")
droite.set_xlabel("% de conversion")
droite.set_title("Conversion des campagnes\npar thème", fontsize=10)
droite.tick_params(labelsize=8)
droite.set_xlim(0, themes["conversion_pct"].max() * 1.25)
figure_territoires = enregistrer(fig, "territoires_campagnes")


# ---------------- outils de mise en page ----------------
presentation = Presentation()
presentation.slide_width = Inches(13.333)
presentation.slide_height = Inches(7.5)
VIDE = presentation.slide_layouts[6]


def nouvelle_diapositive(fond=BLANC):
    diapositive = presentation.slides.add_slide(VIDE)
    rectangle(diapositive, 0, 0, 13.333, 7.5, fond)
    return diapositive


def rectangle(diapositive, x, y, l, h, remplissage, bordure=None, arrondi=False, epaisseur=1):
    forme = MSO_SHAPE.ROUNDED_RECTANGLE if arrondi else MSO_SHAPE.RECTANGLE
    rect = diapositive.shapes.add_shape(forme, Inches(x), Inches(y), Inches(l), Inches(h))
    if arrondi:
        rect.adjustments[0] = 0.06
    rect.fill.solid()
    rect.fill.fore_color.rgb = remplissage
    if bordure is None:
        rect.line.fill.background()
    else:
        rect.line.color.rgb = bordure
        rect.line.width = Pt(epaisseur)
    rect.shadow.inherit = False
    return rect


# un paragraphe est soit un texte simple, soit un couple (début en gras, suite)
def texte(diapositive, x, y, l, h, paragraphes, taille=12, couleur=ENCRE, gras=False, alignement=PP_ALIGN.LEFT,
          couleur_titre=SARCELLE, espace=0, ancrage=MSO_ANCHOR.TOP):
    zone = diapositive.shapes.add_textbox(Inches(x), Inches(y), Inches(l), Inches(h))
    cadre = zone.text_frame
    cadre.word_wrap = True
    cadre.vertical_anchor = ancrage
    cadre.margin_left = cadre.margin_right = Inches(0.05)
    cadre.margin_top = cadre.margin_bottom = Inches(0.02)
    if isinstance(paragraphes, str):
        paragraphes = [paragraphes]
    for i, contenu in enumerate(paragraphes):
        paragraphe = cadre.paragraphs[0] if i == 0 else cadre.add_paragraph()
        paragraphe.alignment = alignement
        paragraphe.space_after = Pt(espace)
        morceaux = [(contenu, gras, couleur)] if isinstance(contenu, str) else [(contenu[0] + " ", True, couleur_titre), (contenu[1], False, couleur)]
        for mot, en_gras, teinte in morceaux:
            run = paragraphe.add_run()
            run.text = mot
            run.font.size = Pt(taille)
            run.font.bold = en_gras
            run.font.color.rgb = teinte
            run.font.name = POLICE
    return zone


def bandeau(diapositive, section, titre, synthese):
    rectangle(diapositive, 0, 0, 13.333, 1.15, SARCELLE)
    rectangle(diapositive, 0, 1.15, 13.333, 0.06, OR)
    rectangle(diapositive, 0.5, 0.24, 0.12, 0.3, OR)
    texte(diapositive, 0.72, 0.2, 8, 0.35, section.upper(), 11, OR, gras=True)
    texte(diapositive, 0.5, 0.5, 10.5, 0.6, titre, 24, BLANC, gras=True)
    texte(diapositive, 10.4, 0.25, 2.45, 0.35, "TOGO AI LAB", 12, OR, gras=True, alignement=PP_ALIGN.RIGHT)
    texte(diapositive, 10.4, 0.55, 2.45, 0.35, "Test Data Analyst 2026", 10, BLANC, alignement=PP_ALIGN.RIGHT)
    texte(diapositive, 0.5, 1.32, 12.3, 0.4, synthese, 13, GRIS)


def pied(diapositive, numero, source):
    rectangle(diapositive, 0.5, 7.02, 12.33, 0.01, BORDURE)
    texte(diapositive, 0.5, 7.07, 6.5, 0.3, f"TOGO AI LAB · Test Data Analyst 2026 · {AUTRICE}", 9, GRIS)
    texte(diapositive, 7.0, 7.07, 4.9, 0.3, f"Source : {source}", 9, GRIS, alignement=PP_ALIGN.RIGHT)
    texte(diapositive, 11.95, 7.07, 0.88, 0.3, f"{numero:02d} / {TOTAL:02d}", 9, SARCELLE, gras=True, alignement=PP_ALIGN.RIGHT)


def carte(diapositive, x, y, l, h, titre=None):
    rectangle(diapositive, x, y, l, h, BLANC, BORDURE, arrondi=True)
    if titre:
        texte(diapositive, x + 0.25, y + 0.15, l - 0.5, 0.4, titre, 15, SARCELLE, gras=True)


def carte_kpi(diapositive, x, y, l, h, valeur, libelle, detail, couleur, fond=BLANC, teinte_texte=ENCRE):
    rectangle(diapositive, x, y, l, h, fond, couleur, arrondi=True, epaisseur=1.25)
    rectangle(diapositive, x + 0.08, y, l - 0.16, 0.07, couleur)
    texte(diapositive, x, y + 0.12, l, 0.45, valeur, 20, couleur, gras=True, alignement=PP_ALIGN.CENTER)
    texte(diapositive, x, y + 0.55, l, 0.3, libelle, 10, teinte_texte, gras=True, alignement=PP_ALIGN.CENTER)
    texte(diapositive, x, y + 0.8, l, 0.28, detail, 8, GRIS if fond == BLANC else BORDURE, alignement=PP_ALIGN.CENTER)


def image_dans_carte(diapositive, chemin, x, y, l, h):
    carte(diapositive, x, y, l, h)
    largeur, hauteur = Image.open(chemin).size
    marge = 0.15
    echelle = min((l - 2 * marge) / largeur, (h - 2 * marge) / hauteur)
    lw, lh = largeur * echelle, hauteur * echelle
    diapositive.shapes.add_picture(chemin, Inches(x + (l - lw) / 2), Inches(y + (h - lh) / 2), Inches(lw), Inches(lh))


def diapositive_axe(numero, section, titre, synthese, figure, constats, kpis, source):
    diapositive = nouvelle_diapositive()
    bandeau(diapositive, section, titre, synthese)
    image_dans_carte(diapositive, figure, 0.5, 1.85, 6.9, 3.75)
    carte(diapositive, 7.6, 1.85, 5.23, 5.0, "Constats")
    texte(diapositive, 7.85, 2.45, 4.8, 4.3, constats, 13, espace=14)
    couleurs = [SARCELLE, TURQUOISE, ORANGE]
    for i, (valeur, libelle, detail) in enumerate(kpis):
        carte_kpi(diapositive, 0.5 + i * 2.35, 5.75, 2.2, 1.1, valeur, libelle, detail, couleurs[i])
    pied(diapositive, numero, source)


# ---------------- 1. couverture ----------------
diapositive = nouvelle_diapositive(SARCELLE)
rectangle(diapositive, 0, 0, 0.3, 7.5, OR)
texte(diapositive, 0.9, 0.7, 11, 0.4, "TOGO AI LAB · TEST DATA ANALYST 2026", 13, OR, gras=True)
texte(diapositive, 0.9, 1.25, 11.5, 1.5, ["Services publics numériques", "au Togo"], 38, BLANC, gras=True)
texte(diapositive, 0.9, 2.85, 11.5, 0.5, "Adoption, qualité de service et priorités d'action", 20, OR, gras=True)
texte(diapositive, 0.9, 3.45, 11.5, 0.4, f"Analyse de 8 fichiers fictifs, de janvier 2025 à décembre 2026. Réalisé par {AUTRICE}.", 13, BLANC)
rectangle(diapositive, 0.9, 4.05, 2.2, 0.05, OR)
cartes = [
    (fr(kpi["Part des canaux numériques"]) + " %", "Démarches en ligne", "Web, Mobile ou USSD", TURQUOISE),
    (fr(aboutissement) + " %", "Démarches terminées", f"sur {fr(len(transactions), 0)} transactions", OR),
    (fr(kpi["Respect du délai cible"]) + " %", "Dans le délai promis", "démarches terminées", ORANGE),
    (fr(kpi["Taux de satisfaction"]) + " %", "Usagers satisfaits", "note de 4 ou 5 sur 5", VIOLET),
]
for i, (valeur, libelle, detail, couleur) in enumerate(cartes):
    x = 0.9 + i * 3.0
    rectangle(diapositive, x, 4.75, 2.75, 1.5, SARCELLE_FONCE, couleur, arrondi=True, epaisseur=1.5)
    texte(diapositive, x, 4.9, 2.75, 0.55, valeur, 26, couleur, gras=True, alignement=PP_ALIGN.CENTER)
    texte(diapositive, x, 5.48, 2.75, 0.35, libelle, 12, BLANC, gras=True, alignement=PP_ALIGN.CENTER)
    texte(diapositive, x, 5.82, 2.75, 0.3, detail, 10, BORDURE, alignement=PP_ALIGN.CENTER)
texte(diapositive, 0.9, 6.75, 11.5, 0.35, "Données synthétiques fournies pour le test, à ne pas présenter comme des statistiques officielles.", 10, BORDURE)


# ---------------- 2. démarche ----------------
diapositive = nouvelle_diapositive()
bandeau(diapositive, "Démarche et qualité des données", "Des données corrigées et vérifiées avant l'analyse",
        "Les fichiers bruts restent intacts. Chaque correction est tracée et le modèle est contrôlé contre le double comptage.")
carte(diapositive, 0.5, 1.85, 6.05, 3.75, "Ce qui a été corrigé")
texte(diapositive, 0.75, 2.4, 5.6, 3.1, [
    ("Doublons.", f"18 lignes en double retirées des transactions, ramenées de {fr(nb_brut, 0)} à {fr(len(transactions), 0)}."),
    ("Libellés.", "Canaux, statuts, catégories de tickets et réponses de l'enquête harmonisés."),
    ("Valeurs impossibles.", "Délais négatifs, notes hors échelle et personnes touchées négatives mis à vide et signalés."),
    ("Délai des tickets.", "La colonne en heures contient des jours, il est recalculé à partir des dates."),
    ("Traçabilité.", f"{len(journal)} étapes consignées dans le journal des transformations."),
], 12.5, espace=11)
carte(diapositive, 6.78, 1.85, 6.05, 3.75, "Ce qui reste fragile")
texte(diapositive, 7.03, 2.4, 5.6, 3.1, [
    ("Usagers.", "L'identifiant usager n'est pas fiable, l'enquête ne peut pas être reliée aux transactions."),
    ("Territoire.", "La commune d'une transaction est celle de l'usager, pas celle de la structure."),
    ("Connectivité.", "Mesurée une seule fois par commune, en 2024, 2025 ou 2026."),
    ("Période.", "Décembre 2026 est incomplet et sort des tendances."),
    ("Campagnes.", "Sans groupe témoin, leur effet sur l'usage ne peut pas être prouvé."),
], 12.5, espace=11)
reussis = (controles["resultat"] == "ok").sum()
blocs = [
    ("8", "Fichiers sources", "1 fichier de faits par usage", SARCELLE),
    (str(len(journal)), "Étapes de nettoyage", "docs/journal_transformations.csv", TURQUOISE),
    (f"{reussis} / {len(controles)}", "Contrôles du modèle", "clés, jointures et totaux", ORANGE),
    ("8", "KPI sur 5 dimensions", "chaque taux issu de sommes", VIOLET),
]
for i, (valeur, libelle, detail, couleur) in enumerate(blocs):
    carte_kpi(diapositive, 0.5 + i * 3.11, 5.75, 2.95, 1.1, valeur, libelle, detail, couleur)
pied(diapositive, 2, "8 fichiers fournis, traitement src/nettoyage.py et src/modele.py")


# ---------------- 3. adoption ----------------
diapositive_axe(
    3, "Axe 1 · Adoption", "Le numérique domine mais ne progresse plus",
    "Huit démarches sur dix passent par le Web, le Mobile ou l'USSD, une part stable depuis début 2025.",
    figure_adoption,
    [
        ("Part stable.", f"{fr(part_annee[2025])} % en 2025 et {fr(part_annee[2026])} % en 2026 sur les mois complets, sans écart réel (p = {fr(p_annee, 2)})."),
        ("Le Web en tête.", f"{fr(canaux['Web'], 0)} démarches sur le Web, {fr(canaux['Mobile'], 0)} sur Mobile, {fr(canaux['Guichet assisté'], 0)} au guichet assisté et {fr(canaux['USSD'], 0)} par USSD."),
        ("Usage réparti.", f"Les douze services comptent entre {par_service.min()} et {par_service.max()} transactions chacun."),
        ("Prudence territoriale.", "Le nombre de transactions par commune ne suit pas la population, les écarts entre régions sont donc fragiles."),
    ],
    [
        (fr(kpi["Part des canaux numériques"]) + " %", "Part du numérique", f"{fr(len(transactions), 0)} transactions"),
        (fr(volume_mensuel, 0), "Transactions par mois", f"{mois_complets['mois'].nunique()} mois complets"),
        (fr(kpi["Transactions pour 100 000 habitants"]), "Pour 100 000 habitants", "sur les deux années"),
    ],
    "transactions_usagers, janvier 2025 à novembre 2026",
)


# ---------------- 4. qualité de service ----------------
str_a, str_b = en_dessous.index[:2]
diapositive_axe(
    4, "Axe 2 · Qualité de service", "Les cibles de délai sont hors d'atteinte, pas les services",
    "Tous les dossiers sont traités en quatre jours environ, alors que quatre services promettent un jour.",
    figure_qualite,
    [
        ("Même rythme partout.", f"Le délai médian est de 4 jours pour onze services sur douze, sans différence réelle entre eux (p = {fr(p_delais, 2)})."),
        ("Cibles à un jour.", f"Les quatre services concernés ne respectent leur cible que dans {fr(cibles_un_jour.min())} à {fr(cibles_un_jour.max())} % des cas."),
        ("Deux structures en retrait.", f"{str_a} et {str_b} terminent {fr(en_dessous.loc[str_a, 'taux_pct'])} % et {fr(en_dessous.loc[str_b, 'taux_pct'])} % des démarches, contre {fr(aboutissement)} % en moyenne."),
        ("Abandons.", f"La prise de rendez-vous est abandonnée dans {fr(abandon_rdv)} % des cas, contre {fr(abandon_global)} % en moyenne."),
    ],
    [
        (fr(kpi["Respect du délai cible"]) + " %", "Dans le délai cible", f"{fr(denominateur['Respect du délai cible'], 0)} démarches terminées"),
        (fr(aboutissement) + " %", "Démarches terminées", f"{fr(len(transactions), 0)} transactions"),
        (fr(en_3_jours, 0) + " %", "Terminées en 3 jours", "ou moins"),
    ],
    "transactions_usagers et catalogue des services",
)


# ---------------- 5. assistance et expérience ----------------
maritime = regions.loc["Maritime", "taux_pct"]
diapositive_axe(
    5, "Axe 3 · Assistance et expérience", "L'assistance est lente et la satisfaction reste basse",
    "Un ticket attend trois semaines quelle que soit sa priorité, et moins d'un usager sur deux est satisfait.",
    figure_experience,
    [
        ("Priorité sans effet.", f"Un ticket critique est résolu en {fr(delai_priorite['Critique'], 0)} jours, un ticket faible en {fr(delai_priorite['Faible'], 0)} jours."),
        ("Tickets en suspens.", f"{fr(en_attente, 0)} % des tickets attendent encore une réponse."),
        ("Satisfaction basse.", f"{fr(kpi['Taux de satisfaction'])} % de satisfaits. La région Maritime est la seule nettement au-dessus, avec {fr(maritime)} %."),
        ("Premier levier.", f"La facilité d'utilisation est très liée à la satisfaction (ρ = {fr(rho_facilite, 2)})."),
    ],
    [
        (fr(kpi["Délai médian de résolution"], 0) + " jours", "Délai de résolution", "médiane, tickets clôturés"),
        (fr(kpi["Tickets pour 100 transactions"]), "Tickets pour 100", "transactions"),
        (fr(kpi["Taux de satisfaction"]) + " %", "Usagers satisfaits", f"{fr(denominateur['Taux de satisfaction'], 0)} réponses valides"),
    ],
    "tickets_assistance et enquete_satisfaction",
)


# ---------------- 6. territoires et campagnes ----------------
meilleur_theme = themes.index[-1]
diapositive_axe(
    6, "Axe 4 · Territoires et sensibilisation", "Accompagner compte plus que connecter ou promouvoir",
    "La connexion ne change pas l'usage mais réduit les difficultés, et les campagnes d'accompagnement convertissent le mieux.",
    figure_territoires,
    [
        ("Connexion et usage.", "Aucune mesure de connectivité n'est liée à l'usage ni à la part du numérique par commune."),
        ("Moins de difficultés.", f"Les communes peu connectées ont {fr(tranches.loc['faible', 'pour_100'])} tickets pour 100 transactions, les mieux connectées {fr(tranches.loc['forte', 'pour_100'])}."),
        ("Accompagner convertit.", f"Le thème {meilleur_theme} convertit {fr(themes.loc[meilleur_theme, 'conversion_pct'])} % des personnes touchées. La radio coûte {fr(radio, 0)} FCFA par inscription, le canal le plus cher."),
        ("Effet non prouvé.", f"Après une campagne, les transactions de la commune varient de {fr(variation_commune)} % contre {fr(variation_autres)} % ailleurs, un écart non significatif (p = {fr(p_campagnes, 2)})."),
    ],
    [
        (fr(kpi["Taux de conversion des campagnes"]) + " %", "Conversion", f"{len(campagnes)} campagnes valides"),
        (fr(cout_inscription, 0) + " FCFA", "Coût par inscription", "budget / inscriptions"),
        (fr(tranches.loc["faible", "pour_100"]) + " / " + fr(tranches.loc["forte", "pour_100"]), "Tickets pour 100", "faible / forte connexion"),
    ],
    "couverture_connectivite, tickets et campagnes",
)


# ---------------- 7. feuille de route ----------------
diapositive = nouvelle_diapositive()
bandeau(diapositive, "Feuille de route", "Cinq priorités d'action",
        "Recommandations à valider avec les directions concernées, classées de la plus urgente à la moins urgente.")
priorites = [
    ("Revoir les délais cibles", "Pilote · direction du numérique et services",
     "Fixer des cibles à partir du délai observé de quatre jours et accélérer d'abord les paiements et la prise de rendez-vous.",
     "60 % dans le délai", SARCELLE),
    ("Créer une file d'urgence", "Pilote · équipe d'assistance",
     "Traiter à part les tickets critiques et suivre chaque mois leur délai de résolution.",
     "critiques en 3 jours", ORANGE),
    ("Appuyer deux structures", f"Pilote · tutelle de {str_a} et {str_b}",
     "Analyser leurs rejets et abandons, puis renforcer le personnel et l'organisation.",
     "65 % terminées", TURQUOISE),
    ("Simplifier les parcours", "Pilote · équipes en charge des services",
     "Commencer par la prise de rendez-vous et les paiements, en testant les parcours avec des usagers.",
     "50 % de satisfaits", OR),
    ("Réorienter la sensibilisation", "Pilote · équipe communication",
     "Privilégier l'accompagnement de proximité dans les communes peu connectées, réduire la radio et prévoir des communes témoins.",
     "10 % de conversion", VIOLET),
]
for i, (titre, pilote, action, cible, couleur) in enumerate(priorites):
    y = 1.85 + i * 0.93
    rectangle(diapositive, 0.5, y, 12.33, 0.8, BLANC, BORDURE, arrondi=True)
    rectangle(diapositive, 0.5, y, 0.1, 0.8, couleur)
    rectangle(diapositive, 0.8, y + 0.2, 1.35, 0.4, couleur, arrondi=True)
    texte(diapositive, 0.8, y + 0.2, 1.35, 0.4, f"PRIORITÉ {i + 1}", 10, BLANC if couleur != OR else ENCRE, gras=True, alignement=PP_ALIGN.CENTER, ancrage=MSO_ANCHOR.MIDDLE)
    texte(diapositive, 2.4, y + 0.1, 3.6, 0.35, titre, 13, SARCELLE, gras=True)
    texte(diapositive, 2.4, y + 0.45, 3.6, 0.3, pilote, 9, GRIS, gras=True)
    texte(diapositive, 6.1, y + 0.08, 4.4, 0.65, action, 10.5, ENCRE, ancrage=MSO_ANCHOR.MIDDLE)
    rectangle(diapositive, 10.75, y + 0.15, 1.85, 0.5, BLANC, couleur, arrondi=True, epaisseur=1.5)
    texte(diapositive, 10.75, y + 0.15, 1.85, 0.5, cible, 10, couleur if couleur != OR else ENCRE, gras=True, alignement=PP_ALIGN.CENTER, ancrage=MSO_ANCHOR.MIDDLE)
texte(diapositive, 10.75, 1.58, 1.85, 0.28, "cible proposée", 9, GRIS, alignement=PP_ALIGN.CENTER)
texte(diapositive, 0.5, 6.5, 12.33, 0.5,
      "Méthode. Nettoyage tracé, modèle en étoiles contrôlé, taux calculés à partir de sommes, écarts jugés avec des intervalles de Wilson à 95 %. "
      "Limites. Données fictives, enquête non reliée aux transactions, associations et non causes. Le détail est dans le tableau de bord et la note de synthèse.",
      9, GRIS)
pied(diapositive, 7, "analyses du projet, recommandations à valider")

presentation.save(SORTIE + "restitution.pptx")
print("enregistré", SORTIE + "restitution.pptx", len(presentation.slides), "diapositives")
