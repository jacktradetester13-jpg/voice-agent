from langchain_openai import ChatOpenAI as openai
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv(override=True)

class GetLLMModel:
    def openai():
        model = openai(model='gpt-4o-mini')
        return model

    def gemini():
        model = ChatGoogleGenerativeAI('gemini-2.5-flash')
        return model
    
    def get_llm_model(type: str):
        match type:
            case "1001":
                return GetLLMModel.openai()
            case "1002":
                return GetLLMModel.gemini()