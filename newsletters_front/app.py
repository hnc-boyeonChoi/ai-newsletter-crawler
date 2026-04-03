#!/usr/bin/env python3
import streamlit as st
import requests
import sys
import os

# 부모 디렉터리를 경로에 추가
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'newsletters_back_', 'newsletters_back')))
from sites_config import SITES

# 초기화 함수
def reset_newsletter_state():
    st.session_state.pop('news_data', None)
    st.session_state.pop('selected_articles', None)

# 문서 유형 선택
document_type = st.selectbox(
    ":books: 문서 유형을 선택하세요:",
    ["뉴스레터", "회의록", "기업 리서치", "제품 리서치", "기술 리서치"],
    on_change=reset_newsletter_state
)

# 초기화 (새로고침 시)
if 'news_data' not in st.session_state:
    st.session_state['news_data'] = None
if 'selected_articles' not in st.session_state:
    st.session_state['selected_articles'] = []

# 뉴스레터 선택 시
if document_type == "뉴스레터":
    start_date = st.date_input("시작 날짜")
    end_date = st.date_input("종료 날짜")

    # 사이트 목록 가져오기
    site_options = list(SITES.keys())
    selected_sites = st.multiselect(
        ":globe_with_meridians: 사이트를 선택하세요:",
        options=site_options,
        default=site_options
    )

    ## TO-DO: **카테고리 선택 필터 추가 (다중 선택)**
    #category_options = ["주요 뉴스", "칼럼", "이벤트", "채용", "IT 용어"]
    #selected_categories = st.multiselect(
    #    ":bookmark_tabs: 선택할 카테고리:",
    #    options=category_options,
    #    default=category_options
    #)

    if st.button(":inbox_tray: 뉴스레터 취합"):
        with st.spinner(":arrows_counterclockwise: 백엔드에서 데이터를 가져오는 중..."):
            try:
                params = {"selected_sites": ",".join(selected_sites)}
                if start_date:
                    params["start_date"] = start_date.isoformat()
                if end_date:
                    params["end_date"] = end_date.isoformat()

                response = requests.get("http://localhost:8000/fetch-news-multi/", params=params)
                
                if response.status_code == 200:
                    news_data = response.json()
                    if news_data["status"] == "success" and news_data["data"]:
                        st.success(":white_check_mark: 데이터 수집 완료!")
                        st.session_state['news_data'] = news_data["data"]
                    else:
                        st.warning(":warning: 데이터가 존재하지 않습니다.")
                else:
                    st.error(f":x: 서버 오류 발생! 상태 코드: {response.status_code}")
            except requests.exceptions.ConnectionError:
                st.error(":x: 백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인해주세요.")
            except Exception as e:
                st.error(f":x: 오류: {e}")

    # 뉴스레터 항목 출력
    if st.session_state['news_data']:
        grouped_news = {}
        for article in st.session_state['news_data']:
            site = article.get('site', '알 수 없는 출처')
            if site not in grouped_news:
                grouped_news[site] = []
            grouped_news[site].append(article)

        st.write("### :newspaper: **뉴스레터 목록:**")
        for site, articles in grouped_news.items():
            st.write(f"## :label: **{site}**")
            for index, article in enumerate(articles):
                data_type = article.get("data_type", "unknown")  # 기본값 설정
                category = article.get("category", "미분류")  # 기본값 설정

                if article.get("preview") and article["preview"] != "sub":
                    #TO-DO
                    #if site in SITES and SITES[site].get("fetch_extra_links", False):
                    if site == "moduletter":
                        st.write(f"{article['title']}** [링크]({article['link']}) ({article['date']})")
                        is_selected = False
                    else:
                        is_selected = st.checkbox(
                            f"{article['title']}** [링크]({article['link']}) ({article['date']})",
                            key=f"{site}_{index}"
                        )
                else:
                    label_text = f"<span style='color:gray;'>└ **{article['title']}** [링크]({article['link']}) ({article['date']})</span>"
                    col1, col2 = st.columns([0.05, 0.95])
                    with col1:
                        is_selected = st.checkbox(" ", key=f"{site}_{index}")
                    with col2:
                        st.markdown(f"<span style='color:gray;'>{label_text}</span>", unsafe_allow_html=True)

                if is_selected and article not in st.session_state['selected_articles']:
                    st.session_state['selected_articles'].append(article)
                elif not is_selected and article in st.session_state['selected_articles']:
                    st.session_state['selected_articles'].remove(article)

                if article.get("preview") and article["preview"] != "미리보기 없음":
                    if article["preview"] == "sub": continue
                    if site in SITES and SITES[site].get("fetch_extra_links", False):  continue  
                
                    st.markdown(
                        f"<span style='color:gray;'>└ {article['preview']}</span>",
                        unsafe_allow_html=True
                    )

    # 선택된 뉴스레터 항목 출력
    if st.session_state['selected_articles']:
        st.write("### :white_check_mark: **선택된 뉴스레터 항목:**")
        for article in st.session_state['selected_articles']:
            st.write(
                f"- **{article['title']}** [링크]({article['link']}) ({article['date']})"
            )

    # 문서 생성 버튼
    if st.button(":rocket: 문서 요약"):
        if st.session_state['selected_articles']:
            with st.spinner(":arrows_counterclockwise: 키워드 추출 중..."):
                try:
                    selected_links = [article['link'] for article in st.session_state['selected_articles']]
                    response = requests.post(
                        "http://localhost:8000/extract-keywords/",
                        json={"links": selected_links}
                    )
                    if response.status_code == 200:
                        result = response.json()
                        if result["status"] == "success":
                            st.subheader(":pushpin: 내용 요약")
                            for article in result["keywords"]:
                                if "error" in article:
                                    st.write(f":link: {article['link']} 에러: {article['error']}")
                                else:
                                    st.write(f":link: {article['link']}")
                                    st.write(f"요약: {article['summary']}")

                    else:
                        st.error(f":x: 서버 오류 발생! 상태 코드: {response.status_code}")
                except requests.exceptions.ConnectionError:
                    st.error(":x: 백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인해주세요.")
                except Exception as e:
                    st.error(f":x: 오류: {e}")
        else:
            st.warning(":warning: 선택된 뉴스레터 항목이 없습니다.")

else:
    # 검색
    st.subheader(":mag: 검색어를 입력하세요:")
    search_query = st.text_input("검색어를 입력해주세요:", "")

    if st.button(":newspaper: 최신 기사 검색"):
        if search_query.strip():
            with st.spinner(":arrows_counterclockwise: Tavily API를 통해 기사 검색 중..."):
                try:
                    response = requests.get(
                        "http://localhost:8000/search-news/",
                        params={"query": search_query}
                    )
                    if response.status_code == 200:
                        news_data = response.json()
                        if news_data["status"] == "success" and news_data["data"]:
                            st.success(":white_check_mark: 검색 완료!")
                            st.write("### :newspaper: 검색 결과:")

                            for article in news_data["data"]:
                                title = article.get('title', '제목 없음')
                                link = article.get('url', '#')
                                snippet = article.get('snippet', '설명 없음')
                                st.markdown(
                                    f"- **[{title}]({link})**\n"
                                    f"  > {snippet}"
                                )
                        else:
                            st.warning(":warning: 검색 결과가 없습니다.")
                except Exception as e:
                    st.error(f":x: 오류: {e}")

st.button(":link: Notion에 저장")
