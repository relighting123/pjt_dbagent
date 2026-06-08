# pjt_dbagent — Yeoro DB LangGraph i-agent

Yeoro Oracle DB(TNS)에 연결해 데이터를 조회하고, **사내 Sarang LLM**으로 분석하는 LangGraph 기반 i-agent입니다.

## 아키텍처

```mermaid
flowchart LR
    Q[사용자 질문] --> A[select_query\n쿼리 선택/생성]
    A --> B[execute_query\nYeoro DB 조회]
    B --> C[analyze_data\nSarang LLM 분석]
    C --> R[분석 결과]
```

## 디렉터리 구조

```
config/queries.yaml    # 사전 정의 SQL 쿼리
src/
  config/settings.py   # 환경변수 설정
  db/oracle_client.py  # Oracle TNS 연결
  llm/sarang_llm.py    # 사내 LLM 클라이언트
  agent/
    graph.py           # LangGraph 정의
    nodes.py           # 그래프 노드
    state.py           # Agent 상태
  main.py              # CLI 엔트리포인트
```

## 환경 설정

`.env.example`을 복사해 `.env`를 만듭니다.

```bash
cp .env.example .env
```

| 환경변수 | 설명 |
|---------|------|
| `YEORO_DB_USER` | DB 사용자 |
| `YEORO_DB_PASSWORD` | DB 비밀번호 |
| `YEORO_DB_TNS` | TNS alias (`tnsnames.ora`) |
| `TNS_ADMIN` | `tnsnames.ora` 경로 |
| `YEORO_DB_DSN` | TNS 대신 직접 DSN 사용 시 |
| `SARANG_API_BASE_URL` | 사내 LLM API Base URL |
| `SARANG_API_KEY` | 사내 LLM API Key |
| `SARANG_MODEL_NAME` | 모델명 |
| `QUERIES_CONFIG_PATH` | 쿼리 YAML 경로 |

## 쿼리 설정

`config/queries.yaml`에 분석용 SQL을 등록합니다.

```yaml
queries:
  my_report: |
    SELECT col1, col2 FROM my_table WHERE ROWNUM <= 100

descriptions:
  my_report: "내 보고서용 데이터 조회"
```

i-agent는 사용자 질문에 맞는 쿼리를 자동 선택하거나, 필요 시 SELECT SQL을 생성합니다.

## 설치 및 실행

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# DB 연결 테스트
python -m src.main --test-db

# 데이터 분석
python -m src.main "테이블별 데이터 건수를 분석해줘"
```

## Python에서 사용

```python
from dotenv import load_dotenv
from src.main import run_analysis

load_dotenv()
result = run_analysis("최근 활동 데이터의 추세를 분석해줘")
print(result)
```

## 보안

- 실행 가능한 SQL은 **SELECT만** 허용합니다.
- 조회 행 수는 `MAX_QUERY_ROWS`(기본 500)로 제한됩니다.
