from langchain_core.tools import tool
from dotenv import load_dotenv
import os
from langchain_community.utilities import SerpAPIWrapper

load_dotenv()

@tool(description="langchain web_search")
def web_search(query: str):
   search = SerpAPIWrapper(serpapi_api_key=os.getenv("SERP_API_KEY"))
   response = search.run(query)
   return response