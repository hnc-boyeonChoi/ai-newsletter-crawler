# Newsletter Crawler

> 9개 AI 뉴스레터 소스에서 기사를 **자동 수집** → **선택** → **AI 요약** → **Notion 저장**까지
> 한 화면에서 처리하는 뉴스레터 큐레이션 도구

## 기술 스택

`#FastAPI` `#Streamlit` `#OpenAI` `#BeautifulSoup` `#Notion-API`

## 해결한 문제

AI 뉴스레터를 읽고 팀에 공유할 때 반복되는 작업들이 있었습니다.

| 단계 | 문제 |
|------|------|
| 수집 | 9개 사이트 각각 들어가서 새 글 확인 |
| 선별 | 어떤 게 중요한 글인지 하나씩 읽어보기 |
| 요약 | 영어 뉴스레터는 읽다가 지침 |
| 공유 | 복붙해서 Notion에 정리 |

매주 뉴스레터 큐레이션에 1-2시간 소요. 특히 영어 뉴스레터(theSequence 등)는 읽는 것만으로도 부담이 컸습니다.

**핵심 문제**: 정보는 넘치는데, 수집-선별-요약-공유 과정이 전부 수동

## 해결 방법

FastAPI 백엔드로 9개 소스를 한 번에 크롤링하고, Streamlit UI에서 선택 → OpenAI 요약 → Notion 저장까지 원스톱으로 처리합니다.

## 아키텍처

### 파이프라인 흐름

```
[날짜/소스 선택]
    ↓
[FastAPI 백엔드] → 9개 사이트 병렬 크롤링
    ↓
[뉴스레터 목록] → 제목 + 미리보기로 빠른 선별
    ↓
[기사 선택] → 체크박스로 원하는 기사만 선택
    ↓
[OpenAI 요약] → 선택된 기사들 한국어 요약
    ↓
[Notion 저장] → 요약 결과를 Notion 페이지로 내보내기
```

### 지원 소스 (9개)

| 소스 | 설명 | 언어 |
|------|------|------|
| moduletter | AI 모듈 뉴스레터 | 한국어 |
| selectstar | 데이터/AI 뉴스 | 한국어 |
| techitssue | 기술 이슈 | 한국어 |
| aiKoreaCommunity | AI 코리아 커뮤니티 | 한국어 |
| dailyPrompt | 일간 프롬프트 | 한국어 |
| HAi | HAi 뉴스레터 | 한국어 |
| AI_Breakfast | AI 브렉퍼스트 | 한국어 |
| promptsDaily | 프롬프트 데일리 | 영어 |
| theSequence | The Sequence | 영어 |

## 주요 기능

### 1. 다중 소스 크롤링

```python
@app.get("/fetch-news-multi/")
def get_news_multi(
    start_date: Optional[str],
    end_date: Optional[str],
    selected_sites: Optional[str]
):
    # 선택된 사이트들에서 날짜 범위 내 기사 수집
```

- 날짜 범위 필터링
- 사이트 선택적 크롤링
- 병렬 처리로 빠른 수집

### 2. 빠른 선별 UI

![results](screenshots/04-results.png)

- 소스별로 그룹화된 기사 목록
- 제목 + 첫 문장 미리보기
- 체크박스로 빠른 선택

### 3. AI 요약

![summary](screenshots/08-summary.png)

- OpenAI API로 선택된 기사 요약
- 영어 뉴스레터도 한국어로 요약
- 원문 링크 보존

### 4. Notion 연동

요약된 내용을 Notion 페이지로 저장할 수 있습니다.

## 성과

### Before vs After

| 단계 | Before (수동) | After (자동화) |
|------|---------------|----------------|
| 수집 | 9개 사이트 각각 방문 | 버튼 한 번으로 전체 수집 |
| 선별 | 기사 하나씩 클릭해서 확인 | 목록에서 바로 선별 |
| 요약 | 직접 읽거나 번역기 돌림 | AI가 한국어로 요약 |
| 공유 | 복붙해서 Notion 정리 | 버튼 한 번으로 저장 |
| **총 소요 시간** | **1-2시간** | **10-15분** |

### 핵심 가치

- **영어 뉴스레터 장벽 제거**: theSequence, promptsDaily 같은 영어 소스도 AI 요약으로 쉽게 파악
- **선별 시간 단축**: 9개 소스를 한 화면에서 비교하며 선택
- **팀 공유 간소화**: Notion으로 바로 내보내기

## 스크린샷

### 메인 화면 - 날짜/소스 선택
![main](screenshots/01-main.png)

### 문서 유형 선택
![document-type](screenshots/02-document-type.png)

### 기사 선택
![selected](screenshots/06-selected.png)

### AI 요약 결과
![summary](screenshots/08-summary.png)

## 프로젝트 구조

```
newsletter-crawler/
├── newsletters_back_/
│   └── newsletters_back/
│       ├── app.py              # FastAPI 서버
│       ├── crawler.py          # 사이트별 크롤러
│       ├── keyword_extractor.py # OpenAI 요약
│       ├── sites_config.py     # 사이트별 설정
│       ├── requirements.txt
│       └── .env.example
├── newsletters_front/
│   └── app.py                  # Streamlit UI
├── screenshots/
└── README.md
```

## 설치 및 실행

### 1. 의존성 설치

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r newsletters_back_/newsletters_back/requirements.txt
```

### 2. 환경 변수 설정

```bash
cp newsletters_back_/newsletters_back/.env.example newsletters_back_/newsletters_back/.env
```

`.env` 파일 편집:
```
OPENAI_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here  # 선택
```

### 3. 실행

**백엔드:**
```bash
cd newsletters_back_/newsletters_back
uvicorn app:app --host 0.0.0.0 --port 8000
```

**프론트엔드:**
```bash
cd newsletters_front
streamlit run app.py --server.port 8501
```

### 4. 접속

- Frontend: http://localhost:8501
- Backend API: http://localhost:8000

## 배운 점

1. **크롤링은 사이트마다 다르다**: 각 뉴스레터 사이트의 HTML 구조가 달라서 `sites_config.py`에 사이트별 설정을 분리함

2. **Streamlit의 장점**: 빠른 프로토타이핑. 데이터 표시 + 사용자 입력 + 상태 관리를 파이썬만으로 구현

3. **AI 요약의 가치**: 특히 영어 뉴스레터에서 효과적. 읽는 시간 대폭 단축

4. **선별이 핵심**: 수집보다 "어떤 걸 읽을지 고르는 것"이 더 중요. UI에서 빠른 선별이 가능하도록 설계

## 라이선스

MIT License
