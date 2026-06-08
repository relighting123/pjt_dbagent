# pjt_dbagent

설정한 데이터베이스와 쿼리를 기반으로 **LangGraph** 에이전트가 데이터를 조회·분석하는 프로젝트입니다.  
LLM은 **사내 HTTP 엔드포인트**(OpenAI 호환 API)를 사용합니다.

## 아키텍처

```mermaid
flowchart TD
    A[사용자 질문] --> B[classify_intent]
    B -->|registered_query| C[run_registered_query]
    B -->|ad_hoc_sql| D[run_ad_hoc_sql]
    B -->|general| E[respond_general]
    C --> F[analyze_data]
    D --> F
    F --> G[finalize_response]
    E --> G
    G --> H[답변]
```

| 노드 | 역할 |
|------|------|
| `classify_intent` | 질문을 등록 쿼리 / 임시 SQL / 일반 대화로 분류 |
| `run_registered_query` | `config/queries.yaml`에 정의된 쿼리 실행 |
| `run_ad_hoc_sql` | LLM이 생성한 SELECT 쿼리 실행 |
| `analyze_data` | 조회 결과를 LLM으로 해석·인사이트 도출 |
| `respond_general` | DB 없이 일반 응답 |

## 빠른 시작

### 1. 설치

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

### 2. 환경 변수 설정

```bash
cp .env.example .env
```

`.env` 예시:

```env
LLM_BASE_URL=http://your-llm-server:8000/v1
LLM_API_KEY=your-api-key-here
LLM_MODEL=your-model-name
```

### 3. 샘플 DB 생성 (로컬 테스트용)

```bash
python scripts/init_sample_db.py
```

### 4. 실행

단일 질문:

```bash
python -m src.main "월별 매출 추이 알려줘"
```

대화형:

```bash
python -m src.main --chat
```

## 설정 파일

### `config/databases.yaml`

연결할 DB를 등록합니다.

```yaml
databases:
  analytics:
    name: 분석 DB
    description: 사내 PostgreSQL
    connection_string: postgresql://user:pass@host:5432/analytics
    read_only: true
```

### `config/queries.yaml`

자주 쓰는 분석 쿼리를 등록합니다. 에이전트가 사용자 질문과 매칭해 실행합니다.

```yaml
queries:
  - id: monthly_sales
    name: 월별 매출
    description: 월별 총 매출액과 주문 건수
    database: sample
    sql: |
      SELECT ...
```

## 사내 LLM 연동

`src/llm/http_llm.py`는 **OpenAI Chat Completions 호환 API**를 가정합니다.

- 엔드포인트: `LLM_BASE_URL` (예: `http://llm.internal:8000/v1`)
- 인증: `LLM_API_KEY` (Bearer 토큰)
- 모델명: `LLM_MODEL`

vLLM, Text Generation Inference, 사내 게이트웨이 등 OpenAI 형식을 지원하면 그대로 연결할 수 있습니다.

## 테스트

```bash
python -m unittest discover -s tests -v
```

## 프로젝트 구조

```
config/
  databases.yaml    # DB 연결
  queries.yaml      # 사전 정의 쿼리
src/
  agent/            # LangGraph 노드·그래프
  db/               # SQL 실행
  llm/              # HTTP LLM 클라이언트
  config.py         # 설정 로더
  main.py           # CLI 진입점
scripts/
  init_sample_db.py
```

## 확장 아이디어

- 쿼리 매칭 정확도 향상 (임베딩 기반 검색)
- 스키마 메타데이터 자동 수집 후 ad-hoc SQL 품질 개선
- FastAPI 서버로 API화
- 분석 결과 차트 생성
