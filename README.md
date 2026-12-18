# ClinVar VUS reclassification

Can points-based scoring (Tavtigian) of older evidence anticipate how ClinVar
missense VUS were later reclassified?

## Setup

&#x20;   conda env create -f environment.yml
    conda activate clinvar-vus
    python -m pytest
    python src/download\_clinvar.py
    python src/filter\_vus.py


Releases used: January 2021 (baseline) and November 2026 (follow-up).
File checksums are written to `data/checksums.sha256`.



\## Data sources



ClinVar `variant\_summary` archived releases from NCBI:



| Role | Release | URL |

|---|---|---|

| Baseline | 2021-01 | https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab\_delimited/archive/2021/variant\_summary\_2021-01.txt.gz |

| Follow-up | 2026-11 | https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab\_delimited/archive/variant\_summary\_2026-11.txt.gz |



SHA-256:



&#x20;   93d095f83909d590264d351d08523bc9593c9a3ef0b43f1bc012364853a8adae  variant\_summary\_2021-01.txt.gz

&#x20;   7c39f2d875f3cd1ccd2d568662f06a7df647dd91fc0f51a072a758b08004c72e  variant\_summary\_2026-11.txt.gz



## Status

Cohort construction. Scoring, results and limitations to follow.

