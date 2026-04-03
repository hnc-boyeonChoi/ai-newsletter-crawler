#!/usr/bin/env python3

from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel
from typing import Optional
from typing import List, Dict
from crawler import fetch_news_multi
from dotenv import load_dotenv
from sites_config import SITES
from keyword_extractor import fetch_and_summarize_links, extract_key_points

import requests
import urllib3
import os

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '.env'))
load_dotenv(env_path)
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# SSL 경고 비활성화 (임시 조치)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = FastAPI()

@app.get("/")
def read_root():
    """
    루트 경로 확인용 API
    """
    return {"message": "Welcome to the Multi-Site Backend API"}


@app.get("/fetch-news-multi/")
def get_news_multi(
    start_date: Optional[str] = Query(None, description="시작 날짜 (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="종료 날짜 (YYYY-MM-DD)"),
    selected_sites: Optional[str] = Query(None, description="선택된 사이트 목록 (쉼표로 구분)")
):
    """
    모든 사이트에서 뉴스 데이터를 크롤링하고 날짜 범위로 필터링합니다.
    """
    all_news = []

    if selected_sites:
        site_keys = selected_sites.split(",")
    else:
        site_keys = SITES.keys()

    #for site_key in SITES.keys():
    for site_key in site_keys:
        site_news = fetch_news_multi(site_key, start_date, end_date)
        if site_news.get("status") == "success":
            all_news.extend(site_news["data"])
        else:
            print(f"⚠️ Failed to fetch data from {site_key}: {site_news.get('message', 'Unknown error')}")

    return {"status": "success", "data": all_news}

@app.get("/search-news/")
def search_news(query: str = Query(..., description="검색할 키워드")):
    """
    Tavily API를 사용하여 최신 뉴스를 검색합니다.
    """
    if not TAVILY_API_KEY:
        return {"status": "error", "message": "Tavily API 키가 설정되지 않았습니다."}
    
    try:
        # Tavily API 요청
        response = requests.post(
            "https://api.tavily.com/search",
            json={"api_key": TAVILY_API_KEY, "query": query, "search_depth": "basic"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            return {"status": "success", "data": data.get("results", [])}
        else:
            return {"status": "error", "message": f"API 오류 발생. 상태 코드: {response.status_code}"}
    
    except requests.exceptions.RequestException as e:
        return {"status": "error", "message": str(e)}

@app.post("/fetch-news-multi/")
def post_news_multi(
    start_date: Optional[str] = Query(None, description="시작 날짜 (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="종료 날짜 (YYYY-MM-DD)")
):
    """
    POST 요청을 통해 뉴스 데이터를 가져옵니다.
    """
    all_news = []
    for site_key in SITES.keys():
        site_news = fetch_news_multi(site_key, start_date, end_date)
        if site_news.get("status") == "success":
            all_news.extend(site_news["data"])
        else:
            print(f"⚠️ Failed to fetch data from {site_key}: {site_news.get('message', 'Unknown error')}")

    return {"status": "success", "data": all_news}

class KeywordRequest(BaseModel):
    links: List[str]

@app.post("/extract-keywords/")
async def extract_keywords(request: KeywordRequest):
    links = request.links
    contents = await fetch_and_summarize_links(links)
    keypoints = await extract_key_points(contents)

    return {
        "status": "success",
        "keywords": keypoints
    }