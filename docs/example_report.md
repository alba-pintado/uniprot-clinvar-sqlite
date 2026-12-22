# Query results

## 01_panel_overview
*One row per gene: protein, length, number of annotated features and GO terms*

| symbol   | panel_role   | accession   |   length |   features |   go_terms |
|:---------|:-------------|:------------|---------:|-----------:|-----------:|
| BRCA1    | high         | P38398      |     1863 |         12 |         73 |
| BRCA2    | high         | P51587      |     3418 |         22 |         35 |
| CDH1     | high         | P12830      |      882 |          8 |         61 |
| PALB2    | high         | Q86YC2      |     1186 |         21 |         10 |
| PTEN     | high         | P60484      |      403 |          5 |         91 |
| STK11    | high         | Q15831      |      433 |          4 |         46 |
| TP53     | high         | P04637      |      393 |         26 |        116 |
| ATM      | moderate     | Q13315      |     3056 |          8 |         74 |
| BARD1    | moderate     | Q99728      |      777 |         12 |         40 |
| CHEK2    | moderate     | O96017      |      543 |          5 |         35 |
| MSH6     | moderate     | P52701      |     1360 |          3 |         22 |
| RAD51C   | moderate     | O43502      |      376 |          3 |         23 |
| RAD51D   | moderate     | O75771      |      328 |          1 |         20 |

## 02_classification_by_gene
*ClinVar classification counts per gene (GROUP BY + conditional aggregation)*

| symbol   |   variants |   p_lp |   vus |   b_lb |   conflicting |   pct_vus |
|:---------|-----------:|-------:|------:|-------:|--------------:|----------:|
| BRCA2    |      21863 |   5797 |  4358 |   5905 |          5759 |      19.9 |
| ATM      |      19644 |   3908 |  8412 |   5705 |          1572 |      42.8 |
| BRCA1    |      15633 |   4325 |  2561 |   3760 |          2926 |      16.4 |
| MSH6     |      10611 |   2304 |  4514 |   2508 |          1277 |      42.5 |
| PALB2    |       6842 |   1514 |  2814 |   1734 |           766 |      41.1 |
| CDH1     |       5336 |    665 |  2067 |   1873 |           698 |      38.7 |
| CHEK2    |       4693 |   1109 |  2112 |   1176 |           279 |      45   |
| BARD1    |       4682 |    653 |  2172 |   1405 |           439 |      46.4 |
| PTEN     |       4199 |   1345 |  1632 |    920 |           258 |      38.9 |
| TP53     |       3969 |   1172 |   962 |   1170 |           537 |      24.2 |
| STK11    |       3062 |    416 |  1083 |   1136 |           411 |      35.4 |
| RAD51C   |       2370 |    359 |   743 |    789 |           472 |      31.4 |
| RAD51D   |       2121 |    260 |   935 |    721 |           205 |      44.1 |

## 03_consequence_vs_class
*How the predicted protein consequence relates to the clinical classification*

| consequence        |   variants |   pct_p_lp |   pct_vus |   pct_b_lb |
|:-------------------|-----------:|-----------:|----------:|-----------:|
| missense           |      46207 |        2.5 |      62.3 |        4.7 |
| non-coding / other |      20209 |       16.5 |      17.7 |       54.1 |
| synonymous         |      17038 |        0.2 |       1.2 |       91.8 |
| frameshift         |      14039 |       96.5 |       2.3 |        0.2 |
| nonsense           |       4423 |       96.7 |       1.4 |        0.2 |
| inframe_indel      |       3011 |       47.4 |      46.3 |        1.3 |
| start_lost         |         98 |       62.2 |      22.4 |        0   |

## 04_review_quality
*Evidence level: share of classifications reviewed by an expert panel (3-4 stars)*

| symbol   |   mean_stars |   expert_panel |   pct_expert_panel |
|:---------|-------------:|---------------:|-------------------:|
| BRCA1    |         1.43 |           3436 |               22   |
| BRCA2    |         1.56 |           4204 |               19.2 |
| CDH1     |         1.46 |            330 |                6.2 |
| PTEN     |         1.36 |            240 |                5.7 |
| TP53     |         1.31 |            191 |                4.8 |
| MSH6     |         1.48 |            258 |                2.4 |
| ATM      |         1.44 |            152 |                0.8 |
| PALB2    |         1.42 |             39 |                0.6 |
| BARD1    |         1.46 |              0 |                0   |
| CHEK2    |         1.43 |              0 |                0   |
| RAD51C   |         1.34 |              0 |                0   |
| RAD51D   |         1.44 |              0 |                0   |
| STK11    |         1.37 |              0 |                0   |

## 05_pathogenic_missense_hotspots
*Residues with the most pathogenic missense variants (window functions)*

| symbol   |   protein_pos |   n |   rank_in_gene |
|:---------|--------------:|----:|---------------:|
| PTEN     |           123 |   8 |              1 |
| TP53     |           281 |   8 |              1 |
| BRCA1    |            44 |   7 |              1 |
| PTEN     |            92 |   7 |              2 |
| PTEN     |           124 |   7 |              2 |
| BRCA1    |            24 |   6 |              2 |
| BRCA1    |            27 |   6 |              2 |
| BRCA1    |            39 |   6 |              2 |
| BRCA1    |            64 |   6 |              2 |
| BRCA1    |          1837 |   6 |              2 |
| PTEN     |            15 |   6 |              4 |
| PTEN     |            93 |   6 |              4 |
| PTEN     |           170 |   6 |              4 |
| TP53     |           113 |   6 |              2 |
| TP53     |           151 |   6 |              2 |

## 06_missense_in_domains
*Are pathogenic missense variants enriched inside structured domains? (view + EXISTS subquery)*

| symbol   |   p_lp_missense |   pct_p_lp_in_domain |   b_lb_missense |   pct_b_lb_in_domain |
|:---------|----------------:|---------------------:|----------------:|---------------------:|
| STK11    |              46 |                 97.8 |              29 |                 13.8 |
| PTEN     |             273 |                 96   |              10 |                 70   |
| TP53     |             258 |                 93.4 |             165 |                 27.3 |
| CDH1     |              17 |                 88.2 |             214 |                 59.8 |
| BRCA1    |             228 |                 77.6 |             467 |                 17.8 |
| ATM      |             101 |                 48.5 |             201 |                 19.9 |
| MSH6     |              70 |                  1.4 |              91 |                  3.3 |

## 07_domains_with_most_pathogenic
*Protein features carrying the most P/LP coding variants*

| symbol   | domain                  | residues   |   p_lp_variants |
|:---------|:------------------------|:-----------|----------------:|
| TP53     | DNA binding             | 102-292    |             723 |
| ATM      | FAT                     | 1940-2566  |             695 |
| PTEN     | Phosphatase tensin-type | 14-185     |             651 |
| CHEK2    | Protein kinase          | 220-486    |             451 |
| PTEN     | C2 tensin-type          | 190-350    |             450 |
| ATM      | PI3K/PI4K catalytic     | 2686-2998  |             352 |
| STK11    | Protein kinase          | 49-309     |             260 |
| BRCA1    | BRCT 2                  | 1756-1855  |             247 |
| BRCA1    | BRCT 1                  | 1642-1736  |             246 |
| BRCA1    | RING-type               | 24-65      |             136 |

## 08_shared_dna_repair_go
*Panel genes annotated to DNA double-strand break repair (many-to-many join)*

| go_id      | name                                                                           |   genes | symbols                                  |
|:-----------|:-------------------------------------------------------------------------------|--------:|:-----------------------------------------|
| GO:0000724 | double-strand break repair via homologous recombination                        |       6 | BRCA1, BRCA2, PALB2, ATM, RAD51C, RAD51D |
| GO:0006302 | double-strand break repair                                                     |       4 | BRCA1, BRCA2, ATM, CHEK2                 |
| GO:2000781 | positive regulation of double-strand break repair                              |       1 | ATM                                      |
| GO:1990918 | double-strand break repair involved in meiotic recombination                   |       1 | BRCA2                                    |
| GO:1905168 | positive regulation of double-strand break repair via homologous recombination |       1 | ATM                                      |
| GO:0006303 | double-strand break repair via nonhomologous end joining                       |       1 | ATM                                      |

## 09_conflicting_hotspots
*Genes where laboratories disagree most (conflicting classifications)*

| symbol   |   conflicting |   pct_conflicting |
|:---------|--------------:|------------------:|
| BRCA2    |          5759 |              26.3 |
| RAD51C   |           472 |              19.9 |
| BRCA1    |          2926 |              18.7 |
| TP53     |           537 |              13.5 |
| STK11    |           411 |              13.4 |
| CDH1     |           698 |              13.1 |
| MSH6     |          1277 |              12   |
| PALB2    |           766 |              11.2 |
| RAD51D   |           205 |               9.7 |
| BARD1    |           439 |               9.4 |
| ATM      |          1572 |               8   |
| PTEN     |           258 |               6.1 |
| CHEK2    |           279 |               5.9 |

