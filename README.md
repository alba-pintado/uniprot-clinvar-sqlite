# uniprot-clinvar-sqlite

<p align="center"><img src="docs/banner.png" alt="Project banner" width="100%"></p>

<p align="center"><img src="docs/workflow.svg" alt="Workflow overview" width="100%"></p>

[![CI](https://github.com/alba-pintado/uniprot-clinvar-sqlite/actions/workflows/ci.yml/badge.svg)](https://github.com/alba-pintado/uniprot-clinvar-sqlite/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20|%203.13-EC6C97)
![SQLite](https://img.shields.io/badge/SQLite-3-7A2048)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

> **MSc Bioinformatics · 2.3 SQL & databases** — A normalised **SQLite** database that links a **hereditary breast & ovarian cancer gene panel** to **UniProt** (proteins, domains, GO terms) and **ClinVar** (≈ 105,000 classified variants), built by a tested Python ETL and explored with analytical SQL.

<p align="center"><img src="docs/er_diagram.svg" alt="Entity-relationship diagram" width="100%"></p>

## Why this project
In the SQL course we designed relational schemas and wrote queries in SQLite. In Clinical Genetics we saw the virtual panel used to test patients for hereditary breast and ovarian cancer. This project joins both: it **downloads real public data**, loads it into a schema with **primary and foreign keys, CHECK constraints, cascades, indexes and a view**, and answers clinically meaningful questions with SQL.

**Panel (13 genes):** BRCA1 · BRCA2 · PALB2 · TP53 · PTEN · CDH1 · STK11 (high penetrance) · ATM · CHEK2 · RAD51C · RAD51D · BARD1 · MSH6 (moderate).

## Quick start
```bash
git clone https://github.com/alba-pintado/uniprot-clinvar-sqlite && cd uniprot-clinvar-sqlite
pip install -e ".[dev]"
panel-db-build  --db results/panel.db     # UniProt REST API + ClinVar variant_summary (streamed, ~1-2 min)
panel-db-report --db results/panel.db     # runs sql/queries.sql → results/report.md, tables/*.tsv, figure
pytest                                    # 16 tests on a small fixture of real records
```
Open the database with any SQLite client (`sqlite3 results/panel.db`, DB Browser for SQLite, DBeaver…).

## What the SQL shows
All queries live in [`sql/queries.sql`](sql/queries.sql). The full output is in [`docs/example_report.md`](docs/example_report.md) (ClinVar release of December 2026).

| # | Question | SQL techniques |
|---|---|---|
| 01 | Overview of the panel proteins | correlated subqueries |
| 02 | Classification counts per gene | `GROUP BY` + conditional aggregation |
| 03 | Protein consequence vs clinical class | `COALESCE`, `AVG` of booleans |
| 04 | How many classifications come from expert panels? | aggregation on review stars |
| 05 | Pathogenic missense hotspots | CTE + `RANK() OVER (PARTITION BY …)` |
| 06 | Are pathogenic missense variants enriched in domains? | view + `EXISTS` + `HAVING` |
| 07 | Domains carrying the most pathogenic variants | range join through the view |
| 08 | Genes sharing DNA-repair GO terms | many-to-many join + `GROUP_CONCAT` |
| 09 | Where do laboratories disagree most? | conflicting classifications |

<p align="center"><img src="docs/classification_by_gene.png" alt="ClinVar classification by gene" width="80%"></p>

**Highlights from the current ClinVar release:**
- **Truncating variants are almost always pathogenic** (≈ 97 % of nonsense and frameshift variants are P/LP), whereas **62 % of missense variants are VUS**, which is the bottleneck of clinical interpretation.
- Moderate-penetrance genes such as **BARD1, CHEK2, RAD51D and ATM** have the highest share of VUS (42-46 %).
- Pathogenic missense variants concentrate in structured domains: **TP53** DNA-binding domain (93 % vs 27 % of benign missense), **PTEN** phosphatase domain, **STK11** kinase domain and **BRCA1** RING and BRCT domains.
- Only BRCA1/2 have a sizeable share of **expert-panel** (ENIGMA) classifications (≈ 20 %). For the other genes, most evidence comes from single submitters.

## Design notes
- **Normalisation:** one row per gene, protein, feature, GO term and variant. The protein ↔ GO relationship is many-to-many through `protein_go`.
- **Integrity:** foreign keys with `ON DELETE CASCADE`, `CHECK` constraints (e.g. `end_pos >= start_pos`, `stars BETWEEN 0 AND 4`, enumerations) and `UNIQUE` keys. Tests check that bad inserts are rejected.
- **Transactions:** each loading stage runs inside a single transaction (`with con:`). `PRAGMA foreign_keys = ON` is set *outside* the transaction, because SQLite ignores it inside one.
- **Derived fields:** `consequence` and `protein_pos` are parsed from ClinVar's HGVS names (`p.Arg1203Ter` → nonsense at residue 1203), and `sig_class` collapses ClinVar significance into P/LP · VUS · B/LB · Conflicting · Other. The parsers are unit-tested.
- **Reproducible and light:** the ClinVar file (~460 MB) is streamed and filtered on the fly. Nothing large is committed. The test fixture contains 2 real UniProt entries and 300 real ClinVar records.

## Repository layout
```
├── sql/                schema.sql · queries.sql (named queries)
├── src/panel_db/       build.py (ETL) · parse.py (HGVS/ClinVar parsing) · report.py (runs the queries)
├── tests/              unit + integration tests, fixtures of real public records
└── docs/               ER diagram, figure and example report
```

## Data sources and licences
- **UniProtKB/Swiss-Prot** via the [UniProt REST API](https://rest.uniprot.org) — CC BY 4.0.
- **ClinVar** [`variant_summary.txt.gz`](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/) — public domain (NCBI).
- ClinVar classifications change with every release. This database is for **learning and research, not for clinical decisions**.

## References
- The UniProt Consortium (2025). UniProt: the Universal Protein Knowledgebase in 2025. *Nucleic Acids Res* 53:D609.
- Landrum *et al.* (2018). ClinVar: improving access to variant interpretations and supporting evidence. *Nucleic Acids Res* 46:D1062.
- Richards *et al.* (2015). Standards and guidelines for the interpretation of sequence variants (ACMG/AMP). *Genet Med* 17:405.
- den Dunnen *et al.* (2016). HGVS recommendations for the description of sequence variants. *Hum Mutat* 37:564.
- Course material: SQL programming and database management, and Clinical Genetics, MSc in Bioinformatics and Data Science in Precision Medicine (ISCIII).

## Author
**Alba Pintado Rodrigo** · Biologist (UAM) · MSc in Bioinformatics and Data Science in Precision Medicine (ISCIII)
