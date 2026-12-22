"""Pure functions to normalise ClinVar fields (unit-tested)."""
import re

AA3 = ["Ala", "Arg", "Asn", "Asp", "Cys", "Gln", "Glu", "Gly", "His", "Ile", "Leu", "Lys", "Met", "Phe", "Pro", "Ser", "Thr", "Trp", "Tyr", "Val", "Sec"]
_P = re.compile(r"\(p\.([A-Z][a-z]{2})(\d+)([A-Za-z]{3}|\*|=|del|dup|ins|fs|Ter)?([^)]*)\)")

STARS = {
    "practice guideline": 4,
    "reviewed by expert panel": 3,
    "criteria provided, multiple submitters, no conflicts": 2,
    "criteria provided, conflicting classifications": 1,
    "criteria provided, conflicting interpretations": 1,
    "criteria provided, single submitter": 1,
}

def stars(review_status: str) -> int:
    """ClinVar review status → gold stars (0-4)."""
    return STARS.get(review_status.strip().lower(), 0)

def sig_class(significance: str) -> str:
    """Collapse ClinicalSignificance into five classes."""
    s = significance.lower()
    if "conflicting" in s:
        return "Conflicting"
    if "pathogenic" in s and "benign" not in s:
        return "P/LP"
    if "benign" in s and "pathogenic" not in s:
        return "B/LB"
    if "uncertain" in s:
        return "VUS"
    return "Other"

def protein_change(name: str):
    """Return (consequence, residue) from a ClinVar HGVS name such as
    'NM_007294.4(BRCA1):c.5266dup (p.Gln1756fs)'. Returns (None, None) if there is no p. part."""
    m = _P.search(name)
    if not m:
        return None, None
    ref, pos, alt, rest = m.group(1), int(m.group(2)), m.group(3) or "", m.group(4) or ""
    if ref == "Met" and pos == 1:
        cons = "start_lost"
    elif alt in ("Ter", "*"):
        cons = "nonsense"
    elif alt == "fs" or rest.startswith("fs") or "fs" in rest:
        cons = "frameshift"
    elif alt == "=":
        cons = "synonymous"
    elif alt in ("del", "dup", "ins") or rest.startswith(("del", "dup", "ins", "_")):
        cons = "inframe_indel"
    elif alt in AA3:
        cons = "missense" if alt != ref else "synonymous"
    else:
        cons = "other"
    return cons, pos
