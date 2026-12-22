"""Run every named query in sql/queries.sql and write TSV tables, figures and a Markdown report."""
import argparse
import pathlib
import re
import sqlite3

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]

def load_queries(path=ROOT / "sql" / "queries.sql"):
    """Parse '-- name: X' blocks → {name: (description, sql)}."""
    out = {}
    for block in re.split(r"^-- name: ", path.read_text(), flags=re.MULTILINE)[1:]:
        name, rest = block.split("\n", 1)
        desc = re.match(r"-- (.*)\n", rest).group(1)
        out[name.strip()] = (desc, rest.strip().rstrip(";"))
    return out

def run(db: str, outdir: str = "results", figures: bool = True) -> dict:
    con = sqlite3.connect(db); out = pathlib.Path(outdir); (out / "tables").mkdir(parents=True, exist_ok=True)
    res = {}
    for name, (desc, sql) in load_queries().items():
        df = pd.read_sql_query(sql, con); df.to_csv(out / "tables" / f"{name}.tsv", sep="\t", index=False); res[name] = (desc, df)
    if figures:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        c = res["02_classification_by_gene"][1].set_index("symbol")[["p_lp", "vus", "b_lb", "conflicting"]]
        ax = c.div(c.sum(axis=1), axis=0).mul(100).plot.barh(stacked=True, figsize=(8, 4.2), width=.8,
                                                        color=["#7A2048", "#F4A6C0", "#C9B3BD", "#EC6C97"])
        ax.set_xlabel("% of ClinVar variants"); ax.set_ylabel(""); ax.invert_yaxis()
        ax.legend(["P/LP", "VUS", "B/LB", "Conflicting"], ncol=4, frameon=False, loc="lower center", bbox_to_anchor=(.5, 1))
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        plt.tight_layout(); plt.savefig(out / "classification_by_gene.png", dpi=150); plt.close()
    with open(out / "report.md", "w") as f:
        f.write("# Query results\n\n")
        for name, (desc, df) in res.items():
            f.write(f"## {name}\n*{desc}*\n\n{df.head(15).to_markdown(index=False)}\n\n")
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--db", default="results/panel.db"); ap.add_argument("--out", default="results")
    a = ap.parse_args(); run(a.db, a.out); print(f"Report written to {a.out}/report.md")

if __name__ == "__main__":
    main()
