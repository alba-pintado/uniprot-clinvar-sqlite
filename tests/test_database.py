"""Integration tests on a small fixture: 2 real UniProt entries + 300 real ClinVar records (public data)."""
import pathlib
import sqlite3

import pytest

from panel_db.build import build
from panel_db.report import load_queries, run

FX = pathlib.Path(__file__).parent / "fixtures"

@pytest.fixture(scope="module")
def db(tmp_path_factory):
    path = tmp_path_factory.mktemp("db") / "test.db"
    build(str(path), str(FX / "uniprot"), str(FX / "clinvar_subset.tsv.gz"), panel={"TP53": "high", "BRCA1": "high"})
    con = sqlite3.connect(path); con.execute("PRAGMA foreign_keys = ON"); yield con; con.close()

def test_counts(db):
    assert db.execute("SELECT COUNT(*) FROM gene").fetchone()[0] == 2
    assert db.execute("SELECT COUNT(*) FROM protein").fetchone()[0] == 2
    assert db.execute("SELECT COUNT(*) FROM variant").fetchone()[0] == 300

def test_known_proteins(db):
    rows = dict(db.execute("SELECT accession, length FROM protein"))
    assert rows == {"P04637": 393, "P38398": 1863}          # TP53, BRCA1

def test_foreign_key_enforced(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO protein VALUES ('X00000', 999, 'X', 'x', 10, NULL)")

def test_check_constraints(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO domain (accession, feature_type, description, start_pos, end_pos) VALUES ('P04637','Domain','bad',50,10)")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO gene (symbol, panel_role) VALUES ('ABC', 'low')")

def test_cascade_delete(tmp_path):
    p = tmp_path / "c.db"
    build(str(p), str(FX / "uniprot"), str(FX / "clinvar_subset.tsv.gz"), panel={"TP53": "high"})
    con = sqlite3.connect(p); con.execute("PRAGMA foreign_keys = ON")
    con.execute("DELETE FROM gene WHERE symbol = 'TP53'")
    assert con.execute("SELECT COUNT(*) FROM domain").fetchone()[0] == 0
    assert con.execute("SELECT COUNT(*) FROM variant").fetchone()[0] == 0

def test_view_positions_inside_domain(db):
    bad = db.execute("SELECT COUNT(*) FROM variant_in_domain WHERE protein_pos NOT BETWEEN start_pos AND end_pos").fetchone()[0]
    assert bad == 0

def test_truncating_variants_mostly_pathogenic(db):
    pct = db.execute("SELECT AVG(sig_class = 'P/LP') FROM variant WHERE consequence IN ('nonsense', 'frameshift')").fetchone()[0]
    assert pct > 0.8

def test_all_named_queries_run(tmp_path, db):
    db_path = db.execute("PRAGMA database_list").fetchone()[2]
    res = run(db_path, str(tmp_path), figures=False)
    assert set(res) == set(load_queries())
    assert all((tmp_path / "tables" / f"{q}.tsv").exists() for q in res)
