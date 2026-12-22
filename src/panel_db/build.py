"""ETL: download UniProt entries and ClinVar variants for a gene panel and load them into SQLite.

    python -m panel_db.build --db results/panel.db              # real data (downloads ~ 400 MB ClinVar summary, streamed)
    python -m panel_db.build --db test.db --uniprot-dir F --clinvar F.tsv.gz   # offline, from local files
"""
import argparse
import csv
import gzip
import io
import json
import pathlib
import sqlite3
import sys
import urllib.parse
import urllib.request

from .parse import protein_change, sig_class, stars

ROOT = pathlib.Path(__file__).resolve().parents[2]
# Hereditary breast & ovarian cancer virtual panel (course: Genetic Counselling / Clinical Genetics)
PANEL = {
    "BRCA1": "high", "BRCA2": "high", "PALB2": "high", "TP53": "high", "PTEN": "high", "CDH1": "high", "STK11": "high",
    "ATM": "moderate", "CHEK2": "moderate", "RAD51C": "moderate", "RAD51D": "moderate", "BARD1": "moderate", "MSH6": "moderate",
}
UNIPROT = "https://rest.uniprot.org/uniprotkb/search?"
CLINVAR = "https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/variant_summary.txt.gz"
FEATURES = {"Domain", "DNA binding", "Region", "Repeat", "Zinc finger", "Motif"}
csv.field_size_limit(sys.maxsize)

def fetch_uniprot(symbol: str, cache: pathlib.Path) -> dict:
    f = cache / f"{symbol}.json"
    if f.exists():
        return json.loads(f.read_text())
    q = urllib.parse.urlencode({"query": f"gene_exact:{symbol} AND organism_id:9606 AND reviewed:true", "format": "json", "size": 1})
    with urllib.request.urlopen(UNIPROT + q, timeout=60) as r:
        entry = json.load(r)["results"][0]
    cache.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(entry))
    return entry

def load_protein(con, gene_id: int, e: dict):
    acc = e["primaryAccession"]
    name = e["proteinDescription"].get("recommendedName", {}).get("fullName", {}).get("value", "")
    func = next((c["texts"][0]["value"] for c in e.get("comments", []) if c["commentType"] == "FUNCTION"), None)
    con.execute("INSERT INTO protein VALUES (?,?,?,?,?,?)", (acc, gene_id, e["uniProtkbId"], name, e["sequence"]["length"], func))
    for ft in e.get("features", []):
        if ft["type"] in FEATURES and ft["location"]["start"].get("value") and ft["location"]["end"].get("value"):
            con.execute("INSERT INTO domain (accession, feature_type, description, start_pos, end_pos) VALUES (?,?,?,?,?)",
                        (acc, ft["type"], ft.get("description") or ft["type"], ft["location"]["start"]["value"], ft["location"]["end"]["value"]))
    for x in e.get("uniProtKBCrossReferences", []):
        if x["database"] == "GO":
            term = next(p["value"] for p in x["properties"] if p["key"] == "GoTerm")      # e.g. "P:DNA repair"
            aspect, gname = term.split(":", 1)
            con.execute("INSERT OR IGNORE INTO go_term VALUES (?,?,?)", (x["id"], aspect, gname))
            con.execute("INSERT OR IGNORE INTO protein_go VALUES (?,?)", (acc, x["id"]))

def clinvar_rows(source: str):
    """Yield ClinVar rows (dicts) from a local .tsv(.gz) or the NCBI URL, streamed."""
    if source.startswith("http"):
        raw = urllib.request.urlopen(source, timeout=120)
        fh = io.TextIOWrapper(gzip.GzipFile(fileobj=raw), encoding="utf-8", errors="replace")
    else:
        op = gzip.open if source.endswith(".gz") else open
        fh = op(source, "rt", encoding="utf-8", errors="replace")
    reader = csv.reader(fh, delimiter="\t"); header = [h.lstrip("#") for h in next(reader)]
    for row in reader:
        yield dict(zip(header, row))

def load_variants(con, genes: dict, source: str) -> int:
    n = 0
    for r in clinvar_rows(source):
        if r.get("Assembly") != "GRCh38" or r.get("GeneSymbol") not in genes:
            continue
        cons, pos = protein_change(r["Name"])
        con.execute("INSERT OR IGNORE INTO variant VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            int(r["VariationID"]), genes[r["GeneSymbol"]], r["Name"], r["Type"], cons, pos, r["ClinicalSignificance"],
            sig_class(r["ClinicalSignificance"]), r["ReviewStatus"], stars(r["ReviewStatus"]), r["Chromosome"],
            int(r["Start"]) if r["Start"].isdigit() else None, None if r["LastEvaluated"] in ("-", "") else r["LastEvaluated"]))
        n += 1
    return n

def build(db: str, uniprot_dir: str, clinvar: str, panel: dict = PANEL) -> None:
    pathlib.Path(db).unlink(missing_ok=True); pathlib.Path(db).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db); con.execute("PRAGMA foreign_keys = ON")
    con.executescript((ROOT / "sql" / "schema.sql").read_text())
    genes = {}
    with con:                                              # one transaction per stage
        for sym, role in panel.items():
            genes[sym] = con.execute("INSERT INTO gene (symbol, panel_role) VALUES (?,?)", (sym, role)).lastrowid
            load_protein(con, genes[sym], fetch_uniprot(sym, pathlib.Path(uniprot_dir)))
    with con:
        n = load_variants(con, genes, clinvar)
    print(f"{db}: {len(genes)} genes · {con.execute('SELECT COUNT(*) FROM domain').fetchone()[0]} protein features · "
          f"{con.execute('SELECT COUNT(*) FROM go_term').fetchone()[0]} GO terms · {n:,} ClinVar variants")
    con.execute("VACUUM"); con.close()

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default="results/panel.db")
    ap.add_argument("--uniprot-dir", default="data/uniprot", help="cache / offline folder with <SYMBOL>.json")
    ap.add_argument("--clinvar", default=CLINVAR, help="variant_summary.txt.gz path or URL")
    a = ap.parse_args(); build(a.db, a.uniprot_dir, a.clinvar)

if __name__ == "__main__":
    main()
