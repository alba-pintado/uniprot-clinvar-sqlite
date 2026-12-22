from panel_db.parse import protein_change, sig_class, stars


def test_missense():
    assert protein_change("NM_007294.4(BRCA1):c.5096G>A (p.Arg1699Gln)") == ("missense", 1699)

def test_nonsense():
    assert protein_change("NM_007294.4(BRCA1):c.3607C>T (p.Arg1203Ter)") == ("nonsense", 1203)

def test_frameshift():
    assert protein_change("NM_007294.4(BRCA1):c.5266dup (p.Gln1756fs)") == ("frameshift", 1756)
    assert protein_change("NM_000059.4(BRCA2):c.5946del (p.Ser1982fs)") == ("frameshift", 1982)

def test_synonymous_and_noncoding():
    assert protein_change("NM_000546.6(TP53):c.215C>G (p.Pro72=)") == ("synonymous", 72)
    assert protein_change("NM_007294.4(BRCA1):c.5194-12G>A") == (None, None)

def test_inframe():
    assert protein_change("NM_000546.6(TP53):c.733_735del (p.Gly245del)") == ("inframe_indel", 245)

def test_sig_class():
    assert sig_class("Pathogenic/Likely pathogenic") == "P/LP"
    assert sig_class("Likely benign") == "B/LB"
    assert sig_class("Uncertain significance") == "VUS"
    assert sig_class("Conflicting classifications of pathogenicity") == "Conflicting"
    assert sig_class("not provided") == "Other"

def test_stars():
    assert stars("reviewed by expert panel") == 3
    assert stars("criteria provided, single submitter") == 1
    assert stars("no assertion criteria provided") == 0

def test_start_lost():
    assert protein_change("NM_024675.4(PALB2):c.1A>G (p.Met1Val)") == ("start_lost", 1)
