[한국어 / Original README](README.md) | **English overview**

# 2026 Port AI entity matching

Individual DACON entry; [competition](https://dacon.io/competitions/official/236771/overview/) · [data](https://dacon.io/competitions/official/236771/data) · [evaluation](https://dacon.io/competitions/official/236771/overview/evaluation) · [leaderboard](https://dacon.io/competitions/official/236771/leaderboard).

## Scope and historical results
Match noisy ship names, call signs and tonnage to one vessel_id. The final p40a gating policy changes baseline predictions only under specified agreement and margin conditions for non-Hangul ship names. This repository contains the policy and packaging utilities, not the candidate-ranking models or training code.

Historical record checked December 25, 2026: 322/468 final rank; best Public 0.8809476044; final score unknown; 92 submissions. The metric weights Korean-record accuracy 0.7 and other records 0.3. Thresholds were selected with Public feedback, so overfitting is possible.

## Verification
```bash
python -m unittest discover -s tests
python scripts/verify_portfolio.py
```
Python 3.11. [Policy](src/final_policy.py), [score history](reports/public_score_history.csv), [reproduction guide](docs/REPRODUCIBILITY_KO.md), [data setup](data/README.md). Synthetic policy/packaging tests do not reproduce competition inference. Actual inference needs the unpublished model ZIP and official data. I participated individually using AI assistance; Claude helped post-competition test and documentation. No raw data, submissions or weights are distributed.

## Further details
The original README remains the canonical full documentation; this concise English companion preserves the verified scope and limitations. [Portfolio](https://jun5007.github.io/) · [GitHub profile](https://github.com/jun5007)
