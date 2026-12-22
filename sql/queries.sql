-- name: 01_panel_overview
-- One row per gene: protein, length, number of annotated features and GO terms
SELECT g.symbol, g.panel_role, p.accession, p.length,
       (SELECT COUNT(*) FROM domain d WHERE d.accession = p.accession) AS features,
       (SELECT COUNT(*) FROM protein_go pg WHERE pg.accession = p.accession) AS go_terms
FROM gene g JOIN protein p USING (gene_id)
ORDER BY g.panel_role, g.symbol;

-- name: 02_classification_by_gene
-- ClinVar classification counts per gene (GROUP BY + conditional aggregation)
SELECT g.symbol,
       COUNT(*)                        AS variants,
       SUM(v.sig_class = 'P/LP')       AS p_lp,
       SUM(v.sig_class = 'VUS')        AS vus,
       SUM(v.sig_class = 'B/LB')       AS b_lb,
       SUM(v.sig_class = 'Conflicting') AS conflicting,
       ROUND(100.0 * SUM(v.sig_class = 'VUS') / COUNT(*), 1) AS pct_vus
FROM variant v JOIN gene g USING (gene_id)
GROUP BY g.symbol
ORDER BY variants DESC;

-- name: 03_consequence_vs_class
-- How the predicted protein consequence relates to the clinical classification
SELECT COALESCE(v.consequence, 'non-coding / other') AS consequence,
       COUNT(*) AS variants,
       ROUND(100.0 * AVG(v.sig_class = 'P/LP'), 1) AS pct_p_lp,
       ROUND(100.0 * AVG(v.sig_class = 'VUS'), 1)  AS pct_vus,
       ROUND(100.0 * AVG(v.sig_class = 'B/LB'), 1) AS pct_b_lb
FROM variant v
GROUP BY 1
ORDER BY variants DESC;

-- name: 04_review_quality
-- Evidence level: share of classifications reviewed by an expert panel (3-4 stars)
SELECT g.symbol,
       ROUND(AVG(v.stars), 2)                   AS mean_stars,
       SUM(v.stars >= 3)                        AS expert_panel,
       ROUND(100.0 * AVG(v.stars >= 3), 1)      AS pct_expert_panel
FROM variant v JOIN gene g USING (gene_id)
GROUP BY g.symbol
ORDER BY pct_expert_panel DESC;

-- name: 05_pathogenic_missense_hotspots
-- Residues with the most pathogenic missense variants (window functions)
WITH pm AS (
    SELECT g.symbol, v.protein_pos, COUNT(*) AS n
    FROM variant v JOIN gene g USING (gene_id)
    WHERE v.consequence = 'missense' AND v.sig_class = 'P/LP'
    GROUP BY g.symbol, v.protein_pos
)
SELECT symbol, protein_pos, n,
       RANK() OVER (PARTITION BY symbol ORDER BY n DESC) AS rank_in_gene
FROM pm
WHERE n >= 3
ORDER BY n DESC, symbol
LIMIT 15;

-- name: 06_missense_in_domains
-- Are pathogenic missense variants enriched inside structured domains? (view + EXISTS subquery)
WITH m AS (
    SELECT v.variation_id, g.symbol, v.sig_class,
           EXISTS (SELECT 1 FROM variant_in_domain vd
                   WHERE vd.variation_id = v.variation_id AND vd.feature_type IN ('Domain', 'DNA binding', 'Zinc finger')) AS in_domain
    FROM variant v JOIN gene g USING (gene_id)
    WHERE v.consequence = 'missense' AND v.sig_class IN ('P/LP', 'B/LB')
      AND g.gene_id IN (SELECT p.gene_id FROM protein p JOIN domain d USING (accession)
                        WHERE d.feature_type IN ('Domain', 'DNA binding', 'Zinc finger'))
)
SELECT symbol,
       SUM(sig_class = 'P/LP')                                   AS p_lp_missense,
       ROUND(100.0 * AVG(CASE WHEN sig_class = 'P/LP' THEN in_domain END), 1) AS pct_p_lp_in_domain,
       SUM(sig_class = 'B/LB')                                   AS b_lb_missense,
       ROUND(100.0 * AVG(CASE WHEN sig_class = 'B/LB' THEN in_domain END), 1) AS pct_b_lb_in_domain
FROM m
GROUP BY symbol
HAVING p_lp_missense >= 10
ORDER BY pct_p_lp_in_domain DESC;

-- name: 07_domains_with_most_pathogenic
-- Protein features carrying the most P/LP coding variants
SELECT symbol, domain, start_pos || '-' || end_pos AS residues, COUNT(*) AS p_lp_variants
FROM variant_in_domain
WHERE sig_class = 'P/LP' AND feature_type IN ('Domain', 'DNA binding', 'Zinc finger', 'Repeat')
GROUP BY symbol, domain, start_pos, end_pos
ORDER BY p_lp_variants DESC
LIMIT 10;

-- name: 08_shared_dna_repair_go
-- Panel genes annotated to DNA double-strand break repair (many-to-many join)
SELECT t.go_id, t.name, COUNT(*) AS genes, GROUP_CONCAT(g.symbol, ', ') AS symbols
FROM go_term t
JOIN protein_go pg USING (go_id)
JOIN protein p USING (accession)
JOIN gene g USING (gene_id)
WHERE t.aspect = 'P' AND t.name LIKE '%double-strand break repair%'
GROUP BY t.go_id
ORDER BY genes DESC;

-- name: 09_conflicting_hotspots
-- Genes where laboratories disagree most (conflicting classifications)
SELECT g.symbol, SUM(v.sig_class = 'Conflicting') AS conflicting,
       ROUND(100.0 * AVG(v.sig_class = 'Conflicting'), 1) AS pct_conflicting
FROM variant v JOIN gene g USING (gene_id)
GROUP BY g.symbol
ORDER BY pct_conflicting DESC;
