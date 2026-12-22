-- ════════════════════════════════════════════════════════════════════════════
--  uniprot-clinvar-sqlite · relational schema (SQLite)
--  A gene panel linked to UniProt proteins, domains, GO terms and ClinVar variants
-- ════════════════════════════════════════════════════════════════════════════
PRAGMA foreign_keys = ON;

CREATE TABLE gene (
    gene_id      INTEGER PRIMARY KEY,
    symbol       TEXT NOT NULL UNIQUE,           -- HGNC symbol
    panel_role   TEXT NOT NULL CHECK (panel_role IN ('high', 'moderate'))   -- penetrance tier
);

CREATE TABLE protein (
    accession    TEXT PRIMARY KEY,                -- UniProtKB accession (reviewed, human)
    gene_id      INTEGER NOT NULL UNIQUE REFERENCES gene(gene_id) ON DELETE CASCADE,
    entry_name   TEXT NOT NULL,
    protein_name TEXT NOT NULL,
    length       INTEGER NOT NULL CHECK (length > 0),
    function     TEXT
);

CREATE TABLE domain (
    domain_id    INTEGER PRIMARY KEY,
    accession    TEXT NOT NULL REFERENCES protein(accession) ON DELETE CASCADE,
    feature_type TEXT NOT NULL,                   -- Domain, Region, Repeat, Zinc finger…
    description  TEXT NOT NULL,
    start_pos    INTEGER NOT NULL CHECK (start_pos > 0),
    end_pos      INTEGER NOT NULL,
    CHECK (end_pos >= start_pos)
);

CREATE TABLE go_term (
    go_id        TEXT PRIMARY KEY CHECK (go_id LIKE 'GO:%'),
    aspect       TEXT NOT NULL CHECK (aspect IN ('P', 'F', 'C')),   -- process, function, component
    name         TEXT NOT NULL
);

CREATE TABLE protein_go (                         -- many-to-many
    accession    TEXT NOT NULL REFERENCES protein(accession) ON DELETE CASCADE,
    go_id        TEXT NOT NULL REFERENCES go_term(go_id) ON DELETE CASCADE,
    PRIMARY KEY (accession, go_id)
);

CREATE TABLE variant (
    variation_id INTEGER PRIMARY KEY,             -- ClinVar VariationID
    gene_id      INTEGER NOT NULL REFERENCES gene(gene_id) ON DELETE CASCADE,
    name         TEXT NOT NULL,                   -- HGVS as given by ClinVar
    var_type     TEXT NOT NULL,                   -- single nucleotide variant, Deletion…
    consequence  TEXT,                            -- derived from HGVS p.: missense, nonsense, frameshift…
    protein_pos  INTEGER,                         -- residue affected (from HGVS p.), NULL if non-coding
    significance TEXT NOT NULL,                   -- ClinicalSignificance
    sig_class    TEXT NOT NULL CHECK (sig_class IN ('P/LP', 'VUS', 'B/LB', 'Conflicting', 'Other')),
    review_status TEXT NOT NULL,
    stars        INTEGER NOT NULL CHECK (stars BETWEEN 0 AND 4),
    chrom        TEXT NOT NULL,
    pos_grch38   INTEGER,
    last_evaluated TEXT
);

CREATE INDEX idx_variant_gene  ON variant(gene_id);
CREATE INDEX idx_variant_class ON variant(sig_class);
CREATE INDEX idx_domain_acc    ON domain(accession, start_pos, end_pos);

-- Convenience view: every coding variant with the protein domain(s) it falls in
CREATE VIEW variant_in_domain AS
SELECT v.variation_id, g.symbol, v.name, v.consequence, v.protein_pos, v.sig_class, v.stars,
       d.feature_type, d.description AS domain, d.start_pos, d.end_pos
FROM variant v
JOIN gene    g ON g.gene_id  = v.gene_id
JOIN protein p ON p.gene_id  = g.gene_id
JOIN domain  d ON d.accession = p.accession
             AND v.protein_pos BETWEEN d.start_pos AND d.end_pos
WHERE v.protein_pos IS NOT NULL;
