# 재현 및 검증 절차

## 공개 저장소에 포함되는 것

- 최종 p40a 정책 코드
- 제출 ZIP 빌더
- 구조·CRC·실행 검증기
- 점수 이력과 기술 문서

## 포함되지 않는 것

- DACON 원본 `train.csv`, `test.csv`, `vessel_catalog.csv`
- 660MB 이상의 최종 제출 ZIP
- 대형 base 모델 및 사전학습 가중치
- 로컬 캐시와 추론 출력

## 필요한 파일

최종 제출을 동일하게 재패키징하려면 다음 frozen base가 필요하다.

| 파일 | 바이트 | SHA-256 |
| --- | ---: | --- |
| `d31_09_prod40.zip` | 660,318,612 | `344a53d138f46c5e2122cee45f7d2b30b4c9111199879d20729be7844630b897` |

## 환경

Python 3.11 계열과 루트 `requirements.txt`의 패키지를 사용한다.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## 제출 ZIP 생성

```bash
python scripts/build_submission.py \
  --base /path/to/d31_09_prod40.zip \
  --output submissions/d01_01_p40a.zip
```

원본과 동일한 Python 소스, requirements, base ZIP을 사용하면 기대되는 최종 해시는 다음과 같다. ZIP 메타데이터나 파일 시간 차이 때문에 새로 만든 ZIP의 컨테이너 해시는 달라질 수 있으므로 내부 파일 해시도 함께 확인해야 한다.

```text
1442487dff88219460d187a6e5fa3c16a3b730e98d6bb3deea73297ec202ebc3
```

## 정적 검증

```bash
python scripts/verify_submission.py submissions/d01_01_p40a.zip
```

검사 내용:

- ZIP CRC
- `script.py`, `requirements.txt`, `model/base_prod40.zip` 존재
- Python 컴파일
- 파일 크기와 SHA-256 출력

## 실행 검증

```bash
python scripts/verify_submission.py submissions/d01_01_p40a.zip \
  --test /path/to/test.csv \
  --catalog /path/to/vessel_catalog.csv
```

검사 내용:

- 30분 timeout 안에서 실행
- `output/submission.csv` 생성
- 정확히 `sample_id,target_vessel_id` 두 열
- 입력과 동일한 `sample_id` 순서
- 결측 target ID 없음

## 재현성 수준

이 저장소의 재현성은 **최종 추론 정책과 패키징 재현** 수준이다. 대형 frozen base와 전체 과거 모델 가중치를 공개하지 않으므로 공식 데이터에서 최종 모델 전체를 처음부터 재학습하는 end-to-end 재현 패키지는 아니다. 이 제한을 README와 모델 카드에 명시했다.

