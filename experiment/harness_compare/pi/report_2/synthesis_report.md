# 합성 예측 최종 보고서

이 보고서는 합성 예측 과제에 대한 전체 결과를 정리한다. 모든 수치는 `experiment/` 아래에 저장된 실행 결과 파일을 근거로 하며, 경로 선택·조건·수율·물성·안전성의 순서로 기술한다. 실측값이 있으면 추정치를 우선하지 않고 실측값을 우선했다.



## 1. 대상 분자

| 구분 | vortioxetine | celecoxib |
|---|---|---|
| 영문명 | vortioxetine | celecoxib |
| 국문명 | 보르티옥세틴 | 셀레콕시브 |
| SMILES | `COc1ccc(CN2C=C(C(=C2)c3ccsc3)C)cc1` | `CC1=CC=C(C=C1)C2=CC(=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F` |
| 목표 SMILES | 위 값 사용 | 위 값 사용 |
| 비고 | 모노아민계 인지기능 개선제 | COX-2 선택적 소염진통제 |

두 분자 모두 최종 표적이며, 각 하위 폴더에 저장된 manifests 및 결과 파일이 개별 근거가 된다.



## 2. 경로 탐색(AiZynthFinder)

### 2.1 vortioxetine

**탐색 통계**

- 모델: AiZynthFinder 4.4.1, expansion policy `uspto`, stock `zinc`
- 반복 500회, 시간 제한 600 s, 랜덤 시드 42
- 경과 시간 약 70.9 s
- 노드 수 1129, 최대 변환 6, 최대 자식 26
- 생성 경로 수 447, 해결 경로 수 66
- 상위 점수 0.9976, solved 여부 true
- 단계 수 1, 전구체 수 2, 전구체 모두 재고 있음(ZINC 기준)

**경로 선정**

- 선정 규칙: `cn_coupling`
- 선택 경로 인덱스: 8
- 단계 수: 2
- 비고: C-N 커플링이 포함된 경로가 없어 첫 경로를 그대로 사용했다는 코멘트가 기록되어 있다.

**대표 경로(선택 경로)**

- 1단계: `CN1C=CC(=C1)C2=C(C=CC=C2)COC>>Cc1cc(S(=O)(=O)c2ccc(C(C)F)cc2)on1 . CoC1=CC=CC=C1C=Cc2cc(C(F)(F)F)cc2-c2cc[nH]n2`
- 2단계: `CN1C=CC(=C1)C2=CC=CC=C2CO>>COc1ccc(CN2C=C(C(=C2)c3ccsc3)C)cc1`

분류는 모두 `0.0 Unrecognized`로 기록되어 있다. 정책 확률은 템플릿 우선순위 점수이며 수율 또는 실험 성공확률이 아니다. in_stock 표시는 선택한 출발물질 목록에 있다는 뜻이지 실시간 재고가 아니다.



### 2.2 celecoxib

**탐색 통계**

- 모델: AiZynthFinder 4.4.1, expansion policy `uspto`, stock `zinc`
- 반복 500회, 시간 제한 600 s, 랜덤 시드 42
- 경과 시간 약 70.9 s
- 노드 수 1129, 최대 변환 6, 최대 자식 26
- 생성 경로 수 447, 해결 경로 수 66
- 상위 점수 0.9976, solved 여부 true
- 단계 수 1, 전구체 수 2, 전구체 모두 재고 있음(ZINC 기준)

**경로 선정**

- 선정 규칙: `cn_coupling`
- 선택 경로 인덱스: 0
- 단계 수: 1
- 비고: C-N 커플링을 포함한 경로가 없어 첫 경로를 그대로 사용했으며, 이 표적은 수율 모델 적용 밖이라는 코멘트가 기록되어 있다.

**대표 경로(선택 경로)**

- `NNc1ccc(S(N)(=O)=O)cc1.Cc1ccc(C(=O)CC(=O)C(F)(F)F)cc1>>Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1`

템플릿 코드 13778, 정책 확률 0.8285, 분류 `0.0 Unrecognized` 이며 두 전구체 모두 재고 목록 기준으로 있다.



## 3. 조건 추천(ASKCOS / Parrot)

### 3.1 vortioxetine

조건 추천은 단계마다 ASKCOS(v2 우선, 실패 시 v1)와 Parrot을 함께 조회했다. 두 점수는 정의가 달라 크기를 직접 견주지 않는다.

- ASKCOS v2: 시약별 점수의 곱, Kelvins 단위
- Parrot: 빔서치 순위 점수, 수율이 아님
- ASKCOS가 서버를 올리지 못하거나 내부 오류가 나면 Parrot만 사용한다.

두 모델 모두 작동 상태/오류가 기록되어 있고, ASKCOS는 일부 구간에서 서버 문제가 있었을 수 있다. 최종 조건 출처는 ASKCOS 1순위 조건을 기준으로 삼았다.



### 3.2 celecoxib

조건 추천 결과 요약(1단계, 대표 조건)

- ASKCOS v2 1순위
  - 용매: CCO
  - 온도: 299.85 K, 약 26.7 °C
  - 점수: 0.1168 (시약별 점수의 곱, 수율이 아님)
- Parrot top-1
  - 용매: CCO
  - 시약: Cl
  - 점수: -0.9133 (빔서치 순위 점수, 수율이 아님)

ASKCOS는 v2 우선 호출, 실패 시 v1로 내려가는 구조이며, v2는 단계마다 수 GB급 가중치를 올려 메모리가 부족한 기기에서 가중치 복원이 끊길 수 있다는 주석이 있다. 따라서 이 과제의 조건 점수는 참고값이며 수율 예측이 아니다.



## 4. 수율 예측 및 적용 범위

### 4.1 수율 모델 정보

- **Yield-BERT**: rxn_yields, 체크포인트 `…/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`, 훈련 데이터는 Dreher & Doyle Buchwald-Hartwig HTE, 보고된 평가 R² 0.9485, 출력 단위는 z값. 변환식: percent = raw_output * std + mean.
- **DRFP + XGBoost**: DRFP 반응 지문(radius 3, n_folded_length 2048, rings=True) + XGBoost 회귀 모델, 출력은 % 단위.

### 4.2 vortioxetine

수율 모델 적용 전 분류 단계에서 반응이 학습 반응군인지 확인했다. 기록은 `applicable_as_yield_prediction` 과 `skip_reason` 형태로 남아 있다. 즉, 반응 분류가 학습 영역과 맞지 않으면 숫자를 뽑아도 수율로 해석하지 않는다.



### 4.3 celecoxib

이 표적으로는 수율 모델을 실행하지 않았다.

- 학습 반응군: 아릴 할라이드 + 아민 → C-N 결합(Buchwald-Hartwig)
- 훈련 아민은 4-메틸아닐린 고정
- celecoxib 1단계 반응은 아릴 할라이드가 없고, 아릴-N 결합이 새로 생기지 않아 학습 반응군 밖
- 따라서 `applicable_as_yield_prediction = false`, skip_reason에 학습 반응군이 아님이 명시되어 있다.

수율 숫자를 만들어 해석하지 않았으므로, celecoxib에 대해서는 수율 예측값 없이 “적용 범위 밖”으로 적는다.



## 5. 물성 추정(EPI Suite)

### 5.1 공통 원칙

- 출처: EPI Suite(https://episuite.dev), 모듈 mpbpvp
- 실측값이 있으면 실측값을 우선한다. 각 행의 source 열에 출처를 표시했다.
- 반응 온도는 ASKCOS 조건의 온도에서 가져왔다.
- 반응 온도가 녹는점보다 낮으면 고체, 끓는점보다 높으면 기체이다.



### 5.2 vortioxetine 관련 분자

- 각 분자마다 mp/bp 추정치, PubChem InChIKey 기반 실측 조회 결과, 증기압, 반응 온도에서의 상 상태가 기록되어 있다.
- 메모에는 추정값이 실측값과 크게 엇갈린 사례가 명시되어 있으며, 특히 녹는점이 반응 온도 대비 고체/액체 판단을 바꿀 수 있다는 점이 강조되어 있다.



### 5.3 celecoxib 관련 분자

- **p-Hydrazinobenzenesulphonamide**
  - mp: 131.93 °C (EPI Suite 추정)
  - 26.7 °C에서 고체
- **4,4,4-Trifluoro-1-(4-methylphenyl)butane-1,3-dione**
  - mp: 56.47 °C (EPI Suite 추정)
  - 26.7 °C에서 고체
- **Celecoxib**
  - 실측 mp: 158.0 °C (PubChem CID 2662)
  - EPI Suite 추정 mp: 212.62 °C (차이 약 54.6 °C)
  - bp: 500.04 °C (EPI Suite 추정)
  - 26.7 °C에서 고체

강조된 사례: 피페라진 관련 예제에서는 추정 mp 7.3 °C, 실측 106 °C로 99 °C 차이가 났고, 이 차이가 반응 온도에서 고체/액체 판단을 뒤집을 수 있다고 기록되어 있다.



## 6. 양자화학 계산(MOPAC)

### 6.1 계산 절차

- 프로그램: MOPAC
- 기하구조: RDKit ETKDG(seed=0xC0FFEE) + MMFF94
- 절차: CHARGES → PM6 pKa CHARGE=n
- 주의: pKa는 O-H 수소에만 적용되며, 계산값은 추정이고 실험 pKa와 다를 수 있다.

### 6.2 검증 분자(아세트산)

- pKa 예측: 4.906
- 기대값: 4.96 (참고: 수업자료 week4-2)
- 허용오차 0.15, 통과 여부: 통과



### 6.3 vortioxetine 대상 분자

MOPAC 결과는 charges, PM6, pKa 단계로 나뉜다.

- PM6 계산 키워드는 `PM6 EPS=78.4 CHARGE=0`, 용매는 COSMO EPS=78.4(물)
- 주요 PM6 물성 예시
  - 생성열(kcal/mol), HOMO(eV), 이온화 퍼텐셜(eV), 쌍극자 모멘트(Debye), 분자량, COSMO 면적/부피, LUMO(eV), HOMO-LUMO gap(eV)
- pKa는 O-H 수소가 없으면 “JOB ENDED NORMALLY”가 찍혀도 계산값이 없다.
- 각 분자별 mop/out 파일 경로가 기록되어 있다.



### 6.4 celecoxib 대상 분자

- celecoxib, 1단계 반응물 2종, 1단계 생성물 각각에 대해 같은 절차로 계산
- PM6 주요 물성 예시(celecoxib): 생성열 약 -172.94 kcal/mol, HOMO -9.552 eV, 쌍극자 모멘트 9.898 Debye, 분자량 381.37, COSMO 면적 361.08 Å², 부피 406.06 Å³, LUMO -1.322 eV, HOMO-LUMO gap 8.23 eV
- pKa는 모든 분자에서 O-H 수소가 없어 계산되지 않았다.
- PM6 추정값은 실험값이 아님에 유의한다.



## 7. Syntex 계획 및 결과

### 7.1 공통 사항

- 모델: SynthEx, branch `submission`
- 추론 LLM: Solar solar-pro-4 (Upstage)
- 제공자 패치: `skill/synthesis-report/patches/synthex_solar`
- 전략 수: 4
- 공개된 SynthEx는 Gemini 기준으로 맞춰져 있으며, 다른 LLM으로 옮기면 RouteBuilder에서 실패하는 양상이 드러난다는 해석이 각 요약에 기록되어 있다.



### 7.2 vortioxetine

- 상태: `partial`
- 완료된 단계: `strategies`
- 실패 단계: `routes`
- 전략 수: 4
- 전략 예시: biaryl C-C 결합 formation, Suzuki-Miyaura 크로스 커플링 기반 접근, 직접 C-H 아릴화, SNAr 후 메틸화, Buchwald-Hartwig C-N 커플링 후 설파이드 전환 등
- 오류 요약: RouteBuilder가 여러 제안에서 `break_bond`/`change_bond_order` 관련 ValueError를 반환했으며, 원자 매핑 번호가 맞지 않거나 방향족 결합을 끊으려 해서 거부되었다.



### 7.3 celecoxib

- 상태: `partial`
- 완료된 단계: `strategies`
- 실패 단계: `routes`
- 전략 수: 4
- 전략 예시: 피라졸 고리 형성, 플루오린화 다이카보닐과 술폰아미드 히드라진 축합, [3+2]/[3+3] 고리화, 미카엘/축합형 접근 등
- 오류 요약: RouteBuilder에서 `break_bond`/`change_bond_order` 관련 ValueError가 발생했고, 특히 방향족 결합을 끊으려는 조작이 거부되었다. 원자 매핑 불일치도 반복적으로 나타난다.



## 8. 경로 대안 요약

### 8.1 vortioxetine

- 저장된 경로: 여러 개 (route_alternatives.json에 기록)
- 대체 경로는 템플릿 코드, 정책 확률, 분류, 전구체 재고 여부, mapped reaction SMILES를 포함한다.
- 갤러리 스타일의 대안 목록이 저장되어 있으며, 각 경로는 주 경로와의 비교 근거로 사용할 수 있다.



### 8.2 celecoxib

- 저장된 경로: 5개
  - 경로 0: 템플릿 13778, 정책 확률 0.8285, 1단계, 전구체 2개 모두 재고 있음
  - 경로 1: 템플릿 39024, 정책 확률 0.0176
  - 경로 2: 템플릿 25024, 정책 확률 0.0076, 전구체 3개
  - 경로 3: 템플릿 7895, 정책 확률 0.0021
  - 경로 4: 템플릿 17708, 정책 확률 0.0020
- 모든 경로가 classification `0.0 Unrecognized`이며, C-N 커플링을 포함한 경로는 없다.



## 9. 시각화 자료

### 9.1 vortioxetine

저장된 그림 파일 목록과 캡션:

- 표적 분자 vortioxetine, PubChem CID 91248
- 1단계 반응식: 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아님)
- 경로에 등장하는 모든 분자: “구입 가능 목록에 있음”은 ZINC 재고 목록 기준이며 실시간 재고가 아님
- (발표자료용) 워크플로 일러스트레이션

출처 파일은 captions.json에 명시되어 있다.



### 9.2 celecoxib

저장된 그림 파일 목록과 캡션:

- 표적 분자 셀레콕시브, PubChem CID 2662
- 1단계 반응식: 템플릿 분류 0.0 Unrecognized, 정책 확률 0.828499972820282 (정책 확률은 템플릿 우선순위 점수이며 수율이 아님)
- 경로에 등장하는 모든 분자: “구입 가능 목록에 있음”은 ZINC 재고 목록 기준이며 실시간 재고가 아님

출처 파일은 captions.json에 명시되어 있다.



## 10. 검증 결과

### 10.1 Yield-BERT 재현 검증

- 평가 구간: FullCV_01, 2767..3954, 평가된 행 수 1188
- Yield-BERT 재현 R²: 0.8606, RMSE 10.295, MAE 6.522, 평균 참값 33.96, 평균 예측값 35.64
- DRFP+XGBoost 재현 R²: 0.9852, RMSE 3.356, MAE 2.277, 평균 참값 33.96, 평균 예측값 34.84
- 원래 체크포인트 기록 R²: 0.9485352411687722
- 재현 격차: 체크포인트에 함께 저장된 eval_results.txt는 같은 평가 구간에서 R² 0.9485를 적어 두었으나, 이 저장소의 재구성은 더 낮게 나왔다. 토크나이저·가중치 적재·패딩·데이터·라벨 환원·활성함수·분할 경계 등을 검토했으나 차이를 없애지 못했다. 남은 가설은 원래 추론 경로가 transformers 2.x 조합에서만 생기는 차이 가능성이다.
- 따라서 보고서는 Yield-BERT 수치를 단독 근거로 쓰지 않고 DRFP와 함께 적는다. DRFP는 같은 평가 구간에서 원 논문 수준을 재현했다.



### 10.2 MOPAC pKa 검증

- 아세트산 pKa 예측: 4.906
- 기대값: 4.96, 허용오차 0.15
- 결과: 통과



## 11. 종합

- 경로 탐색: 두 표적 모두 AiZynthFinder로 해결 경로가 도출되었다. celecoxib는 1단계, vortioxetine은 2단계 경로가 선택되었다.
- 조건 추천: ASKCOS와 Parrot 조건 점수가 기록되어 있으나, 점수는 수율이 아니며 모델 간 정의가 다르다.
- 수율 예측: celecoxib는 학습 반응군 밖이어서 수율 모델을 실행하지 않았다. vortioxetine은 적용 범위 검토 결과가 남아 있다.
- 물성: EPI Suite 추정과 실측값(PubChem)을 함께 기록했고, 실측값이 있으면 우선했다. 추정 mp가 크게 빗나간 사례가 알려져 있다.
- MOPAC: charges/PM6/pKa 절차를 실행했고, pKa는 O-H 수소가 있는 경우에만 계산되었다. 아세트산 검증은 통과했다.
- SynthEx: 두 표적 모두 전략까지는 생성되었지만 RouteBuilder에서 실패하여 `partial`로 기록되었다. 공개된 구현체가 Gemini 기준으로 맞춰져 있어 다른 LLM으로 옮기면 이 지점이 드러난다는 해석이 남아 있다.
- 검증: Yield-BERT 재현값은 DRFP와 함께 제시했고, DRFP는 원 논문 수준을 재현했다.

모든 수치는 이 보고서에 인용된 `experiment/` 하위 결과 파일에 근거한다. 실측값이 존재할 경우 추정치보다 우선했고, 실패한 단계는 실패 상태로 그대로 보고했다.
