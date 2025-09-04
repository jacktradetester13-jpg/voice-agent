from langchain_tavily import TavilyExtract
from dotenv import load_dotenv
from langchain_core.tools import tool
from typing import List

load_dotenv()

@tool(description="Url extraction tool")
def extract_url_with_tavily(urls: List):
        tool = TavilyExtract(
            extract_depth="basic",
            include_images=False,
        )
        return tool.run({"urls": urls})