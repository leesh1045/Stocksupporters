# 전망 평가

`forecasts.csv`에 전망을 발행 시 등록하고 목표일 도래 후 검증한 관측값을 추가한다. 사후에 방향·목표일·기준값·중립 범위를 바꾸지 않는다. Git 이력으로 최초 전망을 보존한다.

- id: 전망별 고유 식별자
- agent: macro_analyst / technical_analyst / company_analyst / sector_analyst / manager
- ticker, report: 종목코드와 최초 보고서 경로
- issued_date, target_date: KST 발행일, 목표 거래일 (미리 거래일 확인)
- baseline: 발행 시점의 검증된 기준 가격
- direction: up / down / flat
- flat_threshold_pct: 발행 시 미리 정한 중립 수익률 범위(예: 1이면 ±1%)
- observed, observed_date, source_url: 목표일 실제 가격, 해당 날짜, 검증 가능한 출처 URL

분할·배당 등 가격 조정 기준을 통일하고 기준 가격의 출처·시각은 원 보고서에 저장한다. 종가를 평가하기로 했다면 장 마감 후 확정 가격만 넣는다. 미도래·관측 누락·관측 날짜 불일치는 적중률 분모에서 제외한다. 표본 수와 미평가 수를 함께 보고한다. 이 도구는 URL 내용이나 시장 가격을 자동 검증하지 않는다.

```sh
python scripts/evaluate.py evaluations/forecasts.csv --as-of 2026-12-03
```

평가일은 실행 당일 KST로 바꾼다. 빈 기록은 `{}`를 반환한다. 숫자 데이터가 없으면 기록을 억지로 만들지 않는다. 이 MVP는 가격 방향 평가만 계산한다. 실적 전망 오차, 산업 지표 등은 목표값·관측값·평가식을 별도 정의하여 보고서에 기록한다. 가격 적중률과 섞지 않는다.
