"""Reproduit les chiffres et les figures 2 à 7 du rapport à partir des fichiers du dépôt.

Usage (depuis la racine du dépôt) :
    pip install openpyxl matplotlib
    python scripts/reproduire_resultats.py

Entrées :
    2_deduplication/corpus_zotero_apres_doublons_1608.csv  (noms des conférences)
    3_selection/tri_corpus_S1_S2.xlsx                      (décisions S1 et S2)
    4_extraction_RQ2/extraction_RQ2.xlsx                   (codage RQ2)
Sorties :
    5_resultats/figures/Figure2 ... Figure7 (PNG) et un récapitulatif dans la console.
"""
import collections
import csv
import re
from pathlib import Path

import matplotlib
import openpyxl

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "5_resultats" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
BX, LT, GR, DK = "#800020", "#d9b3bd", "#9a9a9a", "#333333"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

# ---------------------------------------------------------------- sélection (S1, S2)
ws = openpyxl.load_workbook(ROOT / "3_selection" / "tri_corpus_S1_S2.xlsx")["Corpus"]
rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
# colonnes : 0 ID, 1 Base, 2 Année, 3 Type, 4 Titre, 6 Publication,
#            11 S1 décision, 12 S1 critère, 13 S2 décision, 14 S2 critère
s1_excl = [r for r in rows if r[11] == "Exclure"]
s1_kept = [r for r in rows if r[11] != "Exclure"]
s2_excl = [r for r in s1_kept if r[13] == "Exclure"]
kept = [r for r in rows if r[13] == "Garder"]
N = len(kept)
print(f"Corpus unique : {len(rows)} | exclus S1 : {len(s1_excl)} | conservés S1 : {len(s1_kept)}"
      f" | exclus S2 : {len(s2_excl)} | retenus : {N}")
print("Exclusions S1 :", dict(sorted(collections.Counter(r[12] for r in s1_excl).items())))
print("Exclusions S2 :", dict(sorted(collections.Counter(r[14] for r in s2_excl).items())))

# ---------------------------------------------------------------- Figure 2 : année x type
years = list(range(2022, 2027))
ct = collections.Counter((r[2], r[3]) for r in kept)
conf = [ct[(y, "Conférence")] for y in years]
rev = [ct[(y, "Revue")] for y in years]
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(years, conf, color=BX, label="Conférence")
ax.bar(years, rev, bottom=conf, color=LT, label="Revue")
for y, a, b in zip(years, conf, rev):
    ax.text(y, a + b + 1.5, str(a + b), ha="center", fontweight="bold", color=DK)
ax.set_xticks(years)
ax.set_ylabel("Nombre d'articles")
ax.set_title(f"Publications par année (n = {N})", loc="left", fontweight="bold")
ax.legend(frameon=False, loc="upper left")
ax.set_ylim(0, max(a + b for a, b in zip(conf, rev)) * 1.15)
fig.tight_layout(); fig.savefig(OUT / "Figure2_publications_par_annee.png", dpi=200); plt.close(fig)
print("Par année (conf, revue) :", {y: (c, j) for y, c, j in zip(years, conf, rev)})

# ---------------------------------------------------------------- Figure 3 : base
labs = ["IEEE Xplore", "SpringerLink", "ScienceDirect"]
bc = collections.Counter(r[1] for r in kept)
vals = [bc[b] for b in labs]
fig, ax = plt.subplots(figsize=(6, 3.2))
ax.barh(labs[::-1], vals[::-1], color=BX)
for i, v in enumerate(vals[::-1]):
    ax.text(v + 2, i, f"{v} ({v / N:.0%})", va="center", color=DK)
ax.set_xlim(0, max(vals) * 1.25)
ax.set_xlabel("Nombre d'articles")
ax.set_title(f"Articles par base de données (n = {N})", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig(OUT / "Figure3_articles_par_base.png", dpi=200); plt.close(fig)
print("Par base :", dict(zip(labs, vals)))

# ---------------------------------------------------------------- Figure 4 : lieux
corpus = list(csv.DictReader(open(ROOT / "2_deduplication" / "corpus_zotero_apres_doublons_1608.csv",
                                  encoding="utf-8-sig", newline="")))
conf_name = {c["Title"]: c["Conference Name"] for c in corpus if c["Item Type"] == "conferencePaper"}


def acronyme(nom):
    """Acronyme entre parenthèses en fin de nom de conférence ; ICSE-* regroupés sous ICSE."""
    m = re.findall(r"\(([A-Za-z][A-Za-z0-9\-/& ]{1,20})\)", nom)
    if not m:
        return nom
    a = re.sub(r"\s*['’]?\d{2,4}$", "", m[-1]).strip()
    return "ICSE" if a.startswith("ICSE") else a


cc = collections.Counter(acronyme(conf_name.get(r[4], "")) for r in kept if r[3] == "Conférence")
jc = collections.Counter(r[6] for r in kept if r[3] == "Revue")
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
for ax, cnt, titre, col in ((axs[0], cc, "Conférences (top 8)", BX), (axs[1], jc, "Revues (top 8)", GR)):
    top = cnt.most_common(8)
    L = [k.replace("IEEE Transactions on", "IEEE Trans.")
          .replace("Information and Software Technology", "Inform. & Software Tech.") for k, _ in top][::-1]
    V = [v for _, v in top][::-1]
    ax.barh(L, V, color=col)
    for i, v in enumerate(V):
        ax.text(v + 0.3, i, str(v), va="center", color=DK)
    ax.set_title(titre, loc="left", fontweight="bold")
    ax.set_xlim(0, max(V) * 1.18)
fig.suptitle("Principaux lieux de publication", x=0.01, ha="left", fontweight="bold")
fig.tight_layout(); fig.savefig(OUT / "Figure4_lieux_de_publication.png", dpi=200); plt.close(fig)
print("Conférences :", cc.most_common(8))
print("Revues :", jc.most_common(8))

# ---------------------------------------------------------------- RQ2 (Figures 5 à 7)
ws = openpyxl.load_workbook(ROOT / "4_extraction_RQ2" / "extraction_RQ2.xlsx")["Extraction"]
hdr = [c.value for c in ws[1]]
H = {h: i for i, h in enumerate(hdr)}
ex = list(ws.iter_rows(min_row=2, values_only=True))
A, E, F, Y = (H["Approche / paradigme"], H["Étape du pipeline"], H["Famille de modèle"], H["Année"])
assert len(ex) == N, "le fichier d'extraction doit contenir les mêmes articles que la sélection"

steps = ["Localisation de fautes (FL)", "Explication / Diagnostic", "Réparation automatisée (APR)",
         "Validation / Évaluation de patchs", "Pipeline combiné (FL + APR)", "Pipeline multi-étapes"]
short = ["Localisation (FL)", "Explication / diagnostic", "Réparation (APR)",
         "Validation de patchs", "Combiné FL + APR", "Multi-étapes"]
appr = ["LLM seul (mono-modèle)", "Comparatif / Multi-modèles",
        "Hybride (LLM + analyse statique/symbolique)", "Agentique / Multi-agents"]
appr_lab = ["LLM seul", "Comparatif /\nmulti-modèles", "Hybride (LLM +\nanalyse statique)",
            "Agentique /\nmulti-agents"]


def bubble(xcats, xlabels, key, fichier, titre, xlab):
    cnt = collections.Counter((r[E], key(r)) for r in ex)
    assert sum(cnt.values()) == N
    fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=200)
    mx = max(cnt.values())
    for yi, s in enumerate(steps):
        for xi, c in enumerate(xcats):
            n = cnt[(s, c)]
            if not n:
                continue
            sz = 2200 * n / mx + 40
            ax.scatter(xi, yi, s=sz, color=BX, alpha=0.78, edgecolors="white", linewidths=0.8)
            if n / mx > 0.12:
                ax.text(xi, yi, str(n), ha="center", va="center", fontsize=9, color="white", fontweight="bold")
            else:
                ax.annotate(str(n), (xi, yi), xytext=(sz ** 0.5 / 2 + 3, 0), textcoords="offset points",
                            ha="left", va="center", fontsize=9, color=DK, fontweight="bold")
    tot = [sum(cnt[(s, c)] for c in xcats) for s in steps]
    ax.set_yticks(range(len(steps)))
    ax.set_yticklabels([f"{l} ({t})" for l, t in zip(short, tot)], fontsize=9)
    xt = [sum(cnt[(s, c)] for s in steps) for c in xcats]
    ax.set_xticks(range(len(xcats)))
    ax.set_xticklabels([f"{l}\n(n = {t})" for l, t in zip(xlabels, xt)], fontsize=8.5)
    ax.set_xlim(-0.6, len(xcats) - 0.4); ax.set_ylim(-0.6, len(steps) - 0.4); ax.invert_yaxis()
    ax.grid(color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
    ax.set_xlabel(xlab, fontsize=9.5)
    ax.set_title(titre, fontsize=11, color=BX, loc="left")
    fig.tight_layout(); fig.savefig(OUT / fichier); plt.close(fig)
    for s, l in zip(steps, short):
        print(f"  {l:<26}", [cnt[(s, c)] for c in xcats])


print("Étape x approche :", [a.split(" (")[0] for a in appr])
bubble(appr, appr_lab, lambda r: r[A], "Figure5_bubble_etape_approche.png",
       f"Étape du pipeline × approche (n = {N})", "Approche / paradigme")
print("Étape x année :", years)
bubble(years, [str(y) for y in years], lambda r: int(r[Y]), "Figure6_bubble_etape_annee.png",
       f"Étape du pipeline × année de publication (n = {N})", "Année")

fam_order = ["Non précisé dans le résumé", "Decoder-only (LLM génératif)", "Multi-familles",
             "Encoder-Decoder (CodePTM)", "Encoder-only (CodePTM)"]
fam_lab = ["Non précisé\ndans le résumé", "Decoder-only\n(LLM génératif)", "Multi-familles",
           "Encoder-Decoder\n(CodePTM)", "Encoder-only\n(CodePTM)"]
fc = collections.Counter(r[F] for r in ex)
v = [fc[f] for f in fam_order]
assert sum(v) == N
fig, ax = plt.subplots(figsize=(7.6, 3.6), dpi=200)
ax.barh(range(5), v, color=[LT] + [BX] * 4); ax.invert_yaxis()
ax.set_yticks(range(5)); ax.set_yticklabels(fam_lab, fontsize=9)
for i, x in enumerate(v):
    ax.text(x + 2, i, f"{x} ({x / N * 100:.1f} %)".replace(".", ","), va="center", fontsize=9)
ax.set_xlim(0, max(v) * 1.22); ax.set_xlabel("Nombre d'articles", fontsize=9.5)
ax.set_title(f"Famille de modèle déclarée dans le résumé (n = {N})", fontsize=11, color=BX, loc="left")
fig.tight_layout(); fig.savefig(OUT / "Figure7_familles_modeles.png"); plt.close(fig)
print("Familles :", dict(zip(fam_order, v)))
print(f"\nFigures écrites dans {OUT.relative_to(ROOT)}")
