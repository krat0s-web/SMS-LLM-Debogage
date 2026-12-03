# Cartographie systématique (SMS) : LLM et débogage automatisé

Matériel de reproduction du rapport *Cartographie systématique de l'utilisation des grands modèles de langage (LLM) pour le débogage automatisé*.
Youcef HEMISSI, Master 1 MIAGE, Université Paris Nanterre, module Recherche et développement (2026).

## Chiffres clés

| Étape | Articles |
|---|---|
| Identification (IEEE Xplore 964, SpringerLink 485, ScienceDirect 172) | 1 621 |
| Après suppression de 13 doublons (Zotero) | 1 608 |
| Exclus en S1 (titres et métadonnées) | 1 277 |
| Conservés après S1 | 331 |
| Exclus en S2 (résumés) | 99 |
| **Corpus final** | **232** |

## Contenu du dépôt

| Dossier | Fichier | Rôle |
|---|---|---|
| `1_identification/` | `ieee_xplore_2026-11-18.csv` / `.ris` | Export IEEE Xplore (requête G1 AND G2, All Metadata, 2017–2026) |
| | `springer_requeteA_2026-11-19.csv` / `.ris` | SpringerLink, requête A (Keywords : G1 ; Title : G2) |
| | `springer_requeteB_2026-11-19.csv` / `.ris` | SpringerLink, requête B (Keywords : G2 ; Title : G1) |
| | `sciencedirect_2026-11-19_collection_zotero.csv` | ScienceDirect : les 172 notices exportées le 19/11/2026 (export de la collection Zotero, avec résumés) |
| `2_deduplication/` | `corpus_zotero_apres_doublons_1608.csv` | Export Zotero des 1 608 notices uniques (les trois bases) |
| `3_selection/` | `tri_corpus_S1_S2.xlsx` | Décisions et critères (CE1–CE7) de S1 et S2 pour chaque notice |
| `4_extraction_RQ2/` | `extraction_RQ2.xlsx` | Codage RQ2 des 232 études (approche, étape du pipeline, famille de modèle), guide de codage et journal d'audit |
| | `springer_37_resumes_crossref.csv` | Récupération par DOI (Zotero / Crossref) des résumés SpringerLink manquants |
| `5_resultats/` | `tableaux_demographie.xlsx` | Tableaux de la démographie (RQ1) |
| | `figures/` | Figures 2 à 7 du rapport |
| `scripts/` | `reproduire_resultats.py` | Recalcule les chiffres et régénère les figures 2 à 7 |

Les chaînes de recherche exactes figurent dans le Tableau 7 du rapport :

- **G1** : `("large language model" OR LLM OR "pre-trained language model" OR GPT OR ChatGPT)`
- **G2** : `(debug* OR "fault localization" OR "bug localization" OR "program repair" OR "bug fix*" OR "bug explanation")`

## Reproduire les résultats

```bash
pip install openpyxl matplotlib
python scripts/reproduire_resultats.py
```

Le script affiche les décomptes de la sélection (S1, S2, critères), la démographie (années, bases, lieux) et les croisements RQ2, puis écrit les figures dans `5_resultats/figures/`.

## Lire le fichier de sélection

Feuille `Corpus` de `tri_corpus_S1_S2.xlsx` :

- colonnes **L/M** : décision et critère de l'étape S1 (titres et métadonnées) ;
- colonnes **N/O** : décision et critère de l'étape S2 (résumés) ;
- corpus final : lignes où la colonne N vaut `Garder`.

Les critères d'inclusion (CI1–CI6) et d'exclusion (CE1–CE7) sont définis dans les tableaux 3 et 4 du rapport.

## Limites connues

- La sélection est close à l'issue de S2 (titre et résumé). La lecture intégrale (S3) est reportée au mémoire.
- 32 notices SpringerLink sans résumé disponible ont été codées sur leur titre (voir la colonne « Commentaire » de `extraction_RQ2.xlsx`).
- ScienceDirect est fourni sous la forme de l'export de sa collection Zotero (format CSV Zotero), et non du fichier natif de l'éditeur.
