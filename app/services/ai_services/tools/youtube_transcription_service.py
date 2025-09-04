from langchain_community.document_loaders import YoutubeLoader
from langchain_core.tools import tool

@tool(description="Youtube video trascription tool")
def youtube_transcription(url: str, lang: str):
    loader = YoutubeLoader.from_youtube_url(
    url,
    add_video_info=True,
    language=["en", "id"],
    translation="en",
)
    try:
      transcript = loader.load()
    except Exception as e:
       transcript = e
       print(e)
    return transcript