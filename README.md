# FashionFinder

AI 기반 패션 상품 이미지 검색 & 크로스 플랫폼 가격비교 서비스.

이미지를 업로드하면 무신사, 에이블리, 29CM에서 가장 유사한 상품을 찾아 가격을 비교해줍니다.

## 핵심 기능

- **이미지 유사도 검색**: OpenCLIP ViT-L/14 기반 프로덕션 레벨 이미지 임베딩
- **멀티모달 검색**: 이미지 + 텍스트(색상, 시즌, 카테고리 등) 결합 검색
- **크로스 플랫폼 가격비교**: 동일/유사 상품의 플랫폼별 가격 한눈에 비교
- **실시간 크롤링**: 무신사, 에이블리, 29CM 공개 데이터 수집

## 기술 스택

| Layer | Tech |
|-------|------|
| **AI Model** | OpenCLIP ViT-L/14 (LAION-2B), Fashion-aware prompt engineering |
| **Vector DB** | ChromaDB (cosine similarity, HNSW index) |
| **Backend** | FastAPI, SQLAlchemy (async), SQLite |
| **Frontend** | Next.js 15, Tailwind CSS v4, Framer Motion |
| **Crawling** | httpx (async), BeautifulSoup, rate-limited |

## 시작하기

### 사전 요구사항

- Python 3.11+
- Node.js 20+
- (선택) Docker & Docker Compose

### 백엔드

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

서버가 `http://localhost:8000`에서 실행됩니다.
API 문서: `http://localhost:8000/docs`

### 프론트엔드

```bash
cd frontend
npm install
npm run dev
```

`http://localhost:3000`에서 접속 가능합니다.

### Docker Compose

```bash
docker compose up --build
```

## 사용법

### 1. 데이터 크롤링

관리 페이지(`/admin`)에서 크롤링을 시작하거나 API로 직접 호출:

```bash
# 무신사 크롤링 시작
curl -X POST "http://localhost:8000/api/v1/crawl/start?platform=musinsa&max_pages=5"

# 전체 플랫폼 크롤링
curl -X POST "http://localhost:8000/api/v1/crawl/start-all?max_pages=3"
```

### 2. 이미지 검색

웹 UI에서 이미지를 드래그 앤 드롭하고, 필요하면 텍스트 설명을 추가합니다.

```bash
# API 직접 호출
curl -X POST "http://localhost:8000/api/v1/search/" \
  -F "image=@my_clothing.jpg" \
  -F "text_query=검정색 블라우스" \
  -F "top_k=20"
```

## 아키텍처

```
User Image/Text → CLIP Embedding → ChromaDB Vector Search
                                          ↓
                              Product DB (SQLite) Join
                                          ↓
                              Ranked Results + Price Compare
```

## 프로젝트 구조

```
fashion-finder/
├── backend/
│   └── app/
│       ├── main.py              # FastAPI 앱 엔트리
│       ├── config.py            # 설정
│       ├── models/              # DB 모델 & Pydantic 스키마
│       ├── crawlers/            # 플랫폼별 크롤러
│       ├── embeddings/          # CLIP 엔진 & ChromaDB
│       ├── search/              # 유사도 검색 엔진
│       └── api/                 # API 라우트
├── frontend/
│   └── src/
│       ├── app/                 # Next.js App Router 페이지
│       ├── components/          # React 컴포넌트
│       ├── lib/                 # 유틸리티 & API 클라이언트
│       └── types/               # TypeScript 타입
├── docker-compose.yml
└── README.md
```

## License

MIT
