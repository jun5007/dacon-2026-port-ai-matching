**한국어 / Original** · [English overview](README_EN.md)

# 2026 Port AI Entity Matching

**항만 문제해결을 위한 AI 기술 공모전** · 개인 참가 · 최종 제출 정책 코드

Selective-ensemble entity matching that links noisy port-call records to a vessel catalog. This repository contains the final gating policy and packaging tools, not the full training pipeline.

[DACON 대회](https://dacon.io/competitions/official/236771/overview/) · [데이터](https://dacon.io/competitions/official/236771/data) · [평가 기준](https://dacon.io/competitions/official/236771/overview/evaluation) · [공식 리더보드](https://dacon.io/competitions/official/236771/leaderboard) · [DACON 프로필 (리하르)](https://dacon.io/myprofile/538894/competition) · [포트폴리오](https://jun5007.github.io/ko/) · [GitHub 프로필](https://github.com/jun5007)

## 30초 요약 / At a glance

| 항목 | 내용 |
|---|---|
| 공식 순위 | **322/468 (상위 68.8%)** |
| Public | 제출 기록 최고 **0.8809476044** |
| 최종 점수 | 미확인 |
| 제출 기록 | 92회 |
| 평가 기준 | 0.7 × 한글 기록 정확도 + 0.3 × 비한글 기록 정확도 ([공식 설명](https://dacon.io/competitions/official/236771/overview/evaluation)) |
| 대회 기간 | 2026.10.12 ~ 2026.11.02 |
| 공개 범위 | 최종 정책 코드 · 패키징 도구 · 실험 기록 |

순위·제출 기록은 2026-12-25 공식 DACON 계정에서 확인했습니다. Public 점수와 최종 순위를 구분합니다.

## 문제와 접근 / Method

입출항 기록의 선명·호출부호·총톤수에는 오타와 표기 차이가 많습니다. 각 기록을 선박 카탈로그의 `vessel_id` 하나에 연결하는 문제입니다.

```mermaid
flowchart LR
  A["입출항 기록<br/>선명·호출부호·총톤수"] --> B["선박 카탈로그 검색"]
  B --> C["후보 랭킹<br/>기본 모델과 하위 모델"]
  C --> D{"최종 정책 p40a<br/>모델 합의 조건 충족?"}
  D -->|예| E["합의한 후보로 교체"]
  D -->|아니요| F["기본 예측 유지"]
  E --> G["vessel_id 제출"]
  F --> G
```

이 저장소에는 최종 정책과 패키징 코드만 있고 검색·랭킹 모델은 포함하지 않습니다.

최종 정책 `p40a`는 기본 모델의 예측을 유지하다가, 선명에 한글이 없는 기록에서 아래 조건 중 하나를 만족할 때만 예측을 바꿉니다.

| 우선순위 | 조건 | 선택 |
|---:|---|---|
| 1 | 독립 모델 `p85`와 `p87`이 같은 후보를 선택 | 두 모델의 후보 |
| 2 | assignment·symbol 모델이 같은 후보를 선택하고 마진의 곱이 0.40 이상 | assignment 후보 |
| 3 | `p85`와 assignment가 같은 후보를 선택하고 forest margin이 0.09 미만 | assignment 후보 |

## 점수 변화 / Public score

| 제출 | 방법 | Public |
|---|---|---:|
| V38 | 평가 데이터 변경 후 기준 모델 | 0.8480 |
| V54 | 한글·별칭 보정 | 0.8763 |
| D29 | assignment·symbol 합의 | 0.8799 |
| D31 | 마진 곱 0.40 조건 | 0.8809 |
| **D01 p40a** | **조건 3 추가, 최종 제출** | **0.8809** |

D31은 0.8808635237, p40a는 0.8809476044입니다. 성능이 떨어진 실험까지 [점수 기록](reports/public_score_history.csv)에 남겼습니다.

![DACON 최종 제출 화면](docs/assets/final_public_score.png)

## 데이터 / Data

입력은 예측할 기록 `test.csv`와 선박 카탈로그 `vessel_catalog.csv`입니다. 출처는 [DACON 대회 데이터](https://dacon.io/competitions/official/236771/data)이며 저장소에는 포함하지 않습니다. 자세한 내용은 [데이터 준비](data/README.md)에 있습니다.

## 코드 및 문서 / Repository guide

- [최종 정책](src/final_policy.py)
- [제출 ZIP 생성](scripts/build_submission.py) · [제출 ZIP 검증](scripts/verify_submission.py)
- [실험 과정](docs/PROGRESS_LOG_KO.md) · [의사결정 기록](docs/DECISION_LOG_KO.md)
- [모델 카드](docs/MODEL_CARD_KO.md) · [재현 절차](docs/REPRODUCIBILITY_KO.md) · [데이터 준비](data/README.md)

## 실행 안내 / Setup

데이터와 모델 없이 정책 규칙과 패키징을 확인할 수 있습니다. Python 3.11에서 추가 패키지 없이 실행됩니다.

```bash
python -m unittest discover -s tests
python scripts/verify_portfolio.py
```

실제 추론에는 공식 데이터와 공개하지 않은 기본 모델 ZIP(660MB)이 필요합니다. 절차는 [재현 문서](docs/REPRODUCIBILITY_KO.md)에 있습니다.

## 검증과 한계 / Verification & limitations

- 보관 중인 최종 제출 ZIP의 SHA-256이 [기록된 해시](artifacts/SHA256SUMS.txt)와 일치합니다.
- 테스트는 합성 입력으로 교체 규칙과 ZIP 생성·검사만 확인합니다. 대회 데이터를 사용한 추론과 점수는 이번 정리에서 재현하지 않았습니다.
- 기본 모델과 하위 모델의 학습 코드는 포함하지 않아 처음부터 재학습할 수 없습니다.
- 마지막 임계값은 Public 점수를 보며 골랐으므로 Public 과적합 가능성이 있습니다.
- 모델 카드의 안정성·실행시간 항목은 대회 당시 기록입니다.

## 기여와 AI 활용 / Contribution

개인 참가 프로젝트입니다. 대회 당시 코드 작성과 실험은 AI 도구와 함께 진행했습니다. 대회가 끝난 뒤 저장소 문서 정리와 테스트 작성에는 Claude를 사용했습니다.

## 공개 원칙 / Data & licensing

대회 원본 데이터, 제출 CSV·ZIP, 모델 가중치, 개인 경로 및 비밀키는 배포하지 않습니다. 대회 규정과 원저작자의 권리를 우선합니다. 별도 오픈소스 라이선스가 지정되지 않았으며, 공개 열람 가능 여부와 제3자의 이용 허가는 다릅니다.

### 아카이브 안전 검사 / Archive integrity

공개 ZIP 검증기는 예상 파일 외의 항목, 중복 파일명, 심볼릭 링크를 거부하고 입력 ZIP에 덮어쓰는 빌드를 금지합니다. 외부 ZIP의 모델·코드 실행은 여전히 신뢰 가능한 원본에 한해서만 수행해야 합니다. 합성 아카이브 테스트는 실제 대회 제출 검증이 아닙니다.
