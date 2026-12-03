# Stocksupporters

Codex의 실제 서브에이전트 4개와 메인 리서치 매니저로 운영하는 주식 분석 MVP. 기본 종목은 SK하이닉스(000660)이며 한국어로 보고한다. 별도 OpenAI API 프로그램 없이 현재 Codex 세션의 도구와 사용량을 사용한다.

| 담당 | 모델 | 추론 강도 |
| --- | --- | --- |
| 매크로 | gpt-6-luna | low |
| 차트 | gpt-6-luna | low |
| 기업 | gpt-6-luna | low |
| 섹터 | gpt-6-luna | low |

메인 모델은 사용자가 Codex에서 선택한 설정을 따른다.

## 시작하기

1. 이 저장소를 Codex 프로젝트로 연다. CLI에서는 저장소 폴더에서 `codex`를 실행한다.
2. 프로젝트를 신뢰한 후 새 세션을 시작해 `.codex/config.toml`과 커스텀 역할을 로드한다. 기존 채팅에 파일을 만들었다고 현재 세션의 모델이 자동 변경되지는 않는다.
3. 아래 요청 또는 `prompts/analyze.md` 내용을 입력한다.

> Stock Supporters 팀으로 오늘 SK하이닉스를 분석해줘. 실제 서브에이전트 4개를 gpt-6-luna, low로 병렬 실행하고 독립 분석, 교차 검증, 반론에 따른 의견 수정 후 보고서를 저장해줘.

다른 종목은 이름과 종목코드를 명시한다. 필요한 기간과 주간/월간 보고서도 지정할 수 있다. 총괄이 요청·결과 전달과 대기를 수행한다. TOML만으로 별도 백그라운드 서비스나 예약 실행이 시작되지는 않는다.

## 결과와 검증

- `reports/daily/`: 날짜·종목별 최종 보고서 및 직전 보고서 대비 변화
- `discussions/`: 담당자별 최초 결과, 반론, 수정 의견, 실행 정보
- `evaluations/`: 사전 등록한 전망과 목표일 관측값, 담당자별 방향 적중률
- `data/`: 허용된 원자료 (API 키나 유료 원문 제외)

평가 방법은 `evaluations/README.md`, 실행 검증 내역은 `docs/validation.md`를 참고한다.

```sh
python -m unittest discover -s tests -v
python scripts/evaluate.py evaluations/forecasts.csv --as-of 2026-12-03
```

## 데이터 접근과 제한

Codex 세션에서 사용할 수 있는 검색·브라우저·연결 도구로 최신 자료를 조사한다. 금융 데이터 API는 내장되어 있지 않다. 공식 통계/공시/IR과 거래소 데이터를 우선하고 기준일·발표일·출처를 보고한다. OHLCV가 없으면 차트 지표를 만들지 않는다. Luna 또는 서브에이전트 기능이 제공되지 않는 환경에서는 제한을 알리고 중단한다. 실제 주문 기능은 없다.

## 설정 근거

2026-12-03 확인한 [공식 Subagents 문서](https://developers.openai.com/codex/subagents)에 따라 `[agents]` 기본 모델/강도와 `.codex/agents/*.toml`의 모델/강도를 모두 명시했다. 네 역할은 `name`, `description`, `developer_instructions`를 갖는다. 사용자 요청에 따라 Luna의 강도는 low다.
