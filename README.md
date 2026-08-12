# Auto Reporter

FastAPI, Vue 3(Vite), SQLite로 구성한 분석 레포트 생성 웹 애플리케이션입니다.

## 실행

### 1. 백엔드

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

API 문서는 `http://127.0.0.1:8000/docs`에서 확인할 수 있습니다.

### 2. 프론트엔드 개발 서버

```powershell
cd frontend
npm install
npm run dev
```

브라우저에서 `http://127.0.0.1:5173`을 엽니다. Vite가 `/api`, `/storage` 요청을 FastAPI로 프록시합니다.

### 3. 단일 FastAPI 서버로 실행

프론트엔드에서 `npm run build`를 먼저 실행한 뒤 FastAPI를 시작하면, 빌드된 Vue 화면도 `http://127.0.0.1:8000`에서 함께 제공됩니다.

## 프로젝트 구조

```text
outputs/
├─ backend/
│  ├─ app/
│  │  ├─ api/routes/       # 분석 종류, 레포트, 헬스체크 API
│  │  ├─ core/             # 경로 및 앱 설정
│  │  ├─ db/               # SQLite 초기화·시드
│  │  ├─ models/           # SQLite repository
│  │  ├─ schemas/          # Pydantic 요청·응답 스키마
│  │  └─ services/         # 코드 검사, 병합, 생성, 업로드 로직
│  ├─ data/auto_reporter.db
│  └─ requirements.txt
├─ frontend/
│  ├─ src/api/             # API client
│  ├─ src/components/      # 메뉴, 카드, 등록·생성·업로드 모달
│  └─ vite.config.js
└─ storage/
   └─ {analysis_type_id}/{job_id}/
      ├─ excel/analysis.xlsx
      └─ report/report.html
```

## 주요 API

| Method | Route | 용도 |
|---|---|---|
| `GET` / `POST` | `/api/analysis-types` | 분석 종류 조회·등록 |
| `PUT` | `/api/analysis-types/{id}` | transform/report 함수 수정 |
| `DELETE` | `/api/analysis-types/{id}` | 분석 종류와 관련 작업·Storage 삭제 |
| `GET` / `POST` | `/api/reports` | 작업 조회·백그라운드 생성 |
| `GET` | `/api/reports/{job_id}` | 처리 상태 폴링 |
| `DELETE` | `/api/reports/{job_id}` | 작업 카드와 해당 Storage 삭제 |
| `POST` | `/api/reports/{job_id}/files/{kind}` | 실패한 Excel/HTML 직접 업로드 |
| `GET` | `/storage/...` | 생성 또는 업로드된 파일 다운로드 |

## 처리 방식

- 의뢰번호마다 원본 DataFrame을 비동기로 불러오며, 최대 5개 동시 조회 후 `pandas.concat(..., ignore_index=True)`로 세로 병합합니다.
- 동기 DB/SDK 조회와 pandas·파일 I/O는 `asyncio.to_thread()`로 이벤트 루프 밖에서 실행합니다.
- 필수 `transform(df)`의 반환 DataFrame을 Excel로 저장합니다.
- 선택 `report(df)`가 등록되어 있으면 반환 HTML을 별도로 저장합니다.
- Excel과 Report 상태를 독립적으로 기록해 `ready`, `processing`, `error`, `unavailable`을 UI에 표시합니다.
- 오류 파일 아이콘을 누르면 서버 재생성 대신 직접 업로드 모달이 열립니다.

> 현재 등록 함수는 제한된 built-in 환경과 AST 검사 후 애플리케이션 프로세스에서 실행됩니다. 신뢰하지 않는 사용자의 코드를 받는 운영 환경에서는 별도 컨테이너/작업 큐로 실행기를 격리하는 것을 권장합니다.
