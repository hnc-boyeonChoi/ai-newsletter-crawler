#!/usr/bin/env python3
import requests
import urllib3
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin
from sites_config import SITES
import dateparser

# SSL 경고 비활성화
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def parse_date_generic(date_raw):
    """
    다양한 날짜 포맷을 시도하여 ISO 형식으로 변환
    """
    date_formats = [
        "%Y. %m. %d.",
        "%d %b %Y",
        "%Y-%m-%d",
        "%d/%m/%Y", 
        "%b %d, %Y",
        "%B %d, %Y",
        "%d %B %Y",
        "%b %d %Y",
        "%d-%b-%Y",
        "%d.%m.%Y",
        "%a, %d %b %Y",
        "%A, %B %d, %Y",
        "%Y/%m/%d",
        "%m/%d/%Y",
        "%d-%m-%Y",
        "%Y%m%d",
        "%a %b %d %H:%M:%S %Y",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%a, %d %b %Y %H:%M:%S %Z"
    ]
    
    if "ago" in date_raw.lower():
        date_obj = dateparser.parse(date_raw)
        return date_obj.date() if date_obj else None
    
    for date_format in date_formats:
        try:
            date_obj = datetime.strptime(date_raw, date_format)
            return date_obj.date()
        except ValueError:
            continue
    
    return None


def validate_date_range(newsletter_date, start_date, end_date):
    """
    날짜 범위 검증
    """
    try:
        if start_date and end_date:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            return start <= newsletter_date <= end
    except ValueError:
        return False
    return True

def fetch_news_multi(site_key, start_date=None, end_date=None):
    site = SITES.get(site_key)
    if not site:
        return {"status": "error", "message": f"Site '{site_key}' is not configured."}
    
    print(f"Fetching data for site: {site_key}")
    url = site["url"]
    selectors = site.get("selectors", {})
    fetch_extra_links = site.get("fetch_extra_links", False)
    data_type = site.get("data_type","html")
    
    try:
        response = requests.get(url, headers=site.get("headers", {}), verify=False)
        if response.status_code != 200:
            return {"status": "error", "message": f"Failed to fetch data. Status code: {response.status_code}"}
        
        newsletters = []
        
        print ("data_type:" , data_type)
        # XML 데이터 처리
        if data_type == "xml":
            root = ET.fromstring(response.content)
            for item in root.findall('.//item'):
                title = item.find('title').text if item.find('title') is not None else 'No Title'
                link = item.find('link').text if item.find('link') is not None else '#'
                pub_date = item.find('pubDate').text if item.find('pubDate') is not None else 'No Date'
                description = item.find('description').text if item.find('description') is not None else 'No Description'

                newsletter_date = parse_date_generic(pub_date)
                if not newsletter_date:
                    print(f"Failed to parse date: {pub_date}")
                    continue
                
                if not validate_date_range(newsletter_date, start_date, end_date):
                    continue
                
                newsletters.append({
                    "title": title,
                    "link": link,
                    "preview": description,
                    "date": str(newsletter_date),
                    "site": site_key
                })

                #추가 링크 크롤링
                if fetch_extra_links:
                    print (site_key)
        
        # JSON 데이터 처리
        elif data_type == "json":
            data = response.json()
            for item in data:
                title = item.get('subject', '제목 없음')
                link = item.get('permanentLink', '#')
                preview = item.get('previewText', '미리보기 없음')
                date_raw = item.get('sentTime', '')

                newsletter_date = parse_date_generic(date_raw.split('T')[0])
                if not newsletter_date:
                    print(f"Failed to parse date: {date_raw}")
                    continue
                
                if not validate_date_range(newsletter_date, start_date, end_date):
                    continue
                
                newsletters.append({
                    "title": title,
                    "link": link,
                    "preview": preview,
                    "date": str(newsletter_date),
                    "site": site_key
                })

                #추가 링크 크롤링
                if fetch_extra_links:
                    print (site_key)
        
        # HTML 데이터 처리
        else:
            soup = BeautifulSoup(response.content, "html.parser")
            for item in soup.select(selectors.get("item", "")):
                title = item.select_one(selectors.get("title", "")).get_text(strip=True) if item.select_one(selectors.get("title", "")) else "제목 없음"
                raw_link = item.select_one(selectors.get("link", ""))["href"] if item.select_one(selectors.get("link", "")) else "#"
                link = urljoin(url, raw_link)
                preview = item.select_one(selectors.get("preview", "")).get_text(strip=True) if item.select_one(selectors.get("preview", "")) else "미리보기 없음"
                
                date_raw = item.select_one(selectors.get("date", "")).get("datetime", "") or item.select_one(selectors.get("date", "")).get_text(strip=True)
                newsletter_date = parse_date_generic(date_raw)

                
                if not newsletter_date:
                    print(f"Failed to parse date: {date_raw}")
                    continue
                
                if not validate_date_range(newsletter_date, start_date, end_date):
                    continue
                
                newsletters.append({
                    "title": title,
                    "link": link,
                    "preview": preview,
                    "date": str(newsletter_date),
                    "site": site_key
                })

                #moduletter , AI_Breakfast
                #if site_key == "moduletter":
                if site_key in ["moduletter", "techitssue"]:
                    response = requests.get(link, verify=False)
                    if response.status_code != 200:
                        print(f"Fetching URL: {link}")   
                        return {"status": "error", "message": f"Failed to fetch data. Status code: {response.status_code}"}

                    soup = BeautifulSoup(response.text, "html.parser")

                    # 대상 태그 찾기 (stb-bold 클래스를 포함하는 <span>)
                    raw_titles = soup.select(".stb-bold")

                    # 필터링된 제목과 링크 리스트
                    extracted_data = []
                    for title in raw_titles:
                        text = title.get_text(strip=True)  # 불필요한 문자 제거 없이 그대로 추출

                        # 폰트 크기 추출
                        style_attr = title.get("style", "")

                        # 18px 이상인 경우만 포함
                        if "font-size: 18px" not in style_attr:
                            continue

                        # **제목 아래에서 적절한 링크 찾기**
                        first_link = None
                        target_link = None

                        # 제목 이후 모든 태그 순회
                        for sibling in title.find_all_next():
                            if sibling.name == "a" and sibling.has_attr("href"):
                                if first_link is None:
                                    first_link = sibling["href"]  # 가장 먼저 나오는 <a> 태그 저장

                                # 특정 style 속성이 있는 경우
                                style_value = sibling.get("style", "")
                                if "text-decoration: underline;" in style_value and "color: #f7585c;" in style_value:
                                    target_link = sibling["href"]
                                    break  # 첫 번째 매칭된 링크를 찾으면 종료
                                
                            # 특정 <span> 태그 내부의 <a> 태그도 탐색
                            if sibling.name == "span" and sibling.has_attr("style"):
                                style_value = sibling["style"]
                                if "text-decoration: underline;" in style_value and "color: #f7585c;" in style_value:
                                    link_in_span = sibling.find("a", href=True)
                                    if link_in_span:
                                        target_link = link_in_span["href"]
                                        break  # 첫 번째 매칭된 링크를 찾으면 종료
                                    
                        # 링크 선택 로직
                        if target_link:  
                            link_url = target_link  # 색상이 변경된 링크 (`color: #f7585c;`)
                        elif first_link:
                            link_url = first_link  # fallback (가장 가까운 <a> 태그의 링크)
                        else:
                            link_url = "링크 없음"

                        # 최종 필터링된 제목과 링크 추가
                        if text:
                            extracted_data.append((text, link_url))

                    # 중복 제거
                    extracted_data = list(dict.fromkeys(extracted_data))

                    # 결과 출력
                    print("\nFiltered Titles with Links (Font-size ≥ 18px):" ,link)
                    for title, extracted_url in extracted_data:
                        newsletters.append({
                            "title": title,
                            "link": extracted_url,
                            "preview": "sub",
                            "date": str(newsletter_date),
                            "site": site_key
                        })

            #추가 링크 크롤링
            if fetch_extra_links:
               print (site_key)

            
        
        return {"status": "success", "data": newsletters}
    
    except Exception as e:
        return {"status": "error", "message": str(e)}
