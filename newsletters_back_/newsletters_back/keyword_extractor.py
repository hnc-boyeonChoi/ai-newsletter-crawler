from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai.content_filter_strategy import PruningContentFilter

from dotenv import load_dotenv
import os

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '.env'))
load_dotenv(env_path)
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
OPENAI_API_KEY = os.getenv("OPEN_API_KEY")

async def extract_key_points(article_contents):
    # OpenAI ChatGPT 모델 초기화
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    results = []
    for article in article_contents:
        content = article.get("content", "")
        if not content:
            results.append({"link": article["link"], "error": "Empty content"})
            continue

        #TO-DO
        # 프롬프트 정의
        prompt = ChatPromptTemplate.from_template(
            "다음 기사의 핵심 내용을 요약해주세요. 페이지의 구성에 대한 설명은 제외하세요. \
            만약'테크잇슈' 사이트라면 [칼럼잇슈] 부분을 요약하면 됩니다.\
            :\n{content}\n\n핵심 내용:"
        )
       
        try:
            # OpenAI 호출
            chain = prompt | llm
            response = await chain.ainvoke({"content": content})
            summary = response.content.strip()
            results.append({"link": article["link"], "summary": summary})
        except Exception as e:
            results.append({"link": article["link"], "error": str(e)})

    return results

async def fetch_and_summarize_links(links):
    browser_config = BrowserConfig(headless=True, verbose=False)
    run_config = CrawlerRunConfig(
        cache_mode=CacheMode.ENABLED,
        markdown_generator=DefaultMarkdownGenerator(
            content_filter=PruningContentFilter(threshold=0.48, threshold_type="fixed", min_word_threshold=0)
        ),
    )

    summaries = []
    async with AsyncWebCrawler(config=browser_config) as crawler:
        for link in links:
            try:
                result = await crawler.arun(url=link, config=run_config)
                content = result.markdown
                summaries.append({"link": link, "content": content})
            except Exception as e:
                summaries.append({"link": link, "error": str(e)})
    return summaries