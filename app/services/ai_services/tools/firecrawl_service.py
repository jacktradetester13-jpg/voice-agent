from langchain_core.tools import tool
from dotenv import load_dotenv
import os
from firecrawl import FirecrawlApp, ScrapeOptions
from .data_cleaning import clean_html, split_text_by_tokens

load_dotenv()

FIRECRAWL_API = os.getenv("FIRECRAWL_API_KEY")

@tool(description="Crawl webpage and return cleaned HTML text chunks")
def webpage_crawler(crawl_url, pagination_range):
    app = FirecrawlApp(api_key=FIRECRAWL_API)
    paginated_urls = [f"{crawl_url}?page={i}" for i in range(1, pagination_range)]
    paginated_urls.insert(0, crawl_url)

    all_pages = []
    
    for url in paginated_urls:
        result = app.crawl_url(
            url,
            limit=1,
            scrape_options=ScrapeOptions(formats=["html"]),
            allow_backward_links=False,
            allow_external_links=False,
            delay=1.0,
            poll_interval=5,
        )
        all_pages.extend(result.data)
    
    with open("raw-html.txt", "w", encoding="utf-8") as f:
        f.write(str(all_pages))

    html_pages = [page.html for page in all_pages]

    if html_pages:
        all_text = "\n\n".join(clean_html(html) for html in html_pages)
        return split_text_by_tokens(all_text)
    else:
        raise RuntimeError("No pages were returned.")
