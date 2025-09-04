from bs4 import BeautifulSoup
import tiktoken
import re

def clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(['iframe','form','script','style','noscript','header','footer','nav','aside','img','meta','link','use', 'svg']):
        tag.decompose()
    for tag in soup.find_all(['strong','b','em','i']):
        tag.unwrap()

    text = soup.get_text(separator="\n")
    text = re.sub(r'\n{2,}', '\n', text).strip()
    text = re.sub(r'[ \t]+', ' ', text)
    return text

def split_text_by_tokens(text: str, max_tokens=3000, model_name="gpt-4o-mini"):
    enc = tiktoken.encoding_for_model(model_name)
    paras = text.split('\n\n')
    chunks, curr, tok = [], [], 0
    for p in paras:
        n = len(enc.encode(p))
        if tok + n > max_tokens:
            chunks.append("\n\n".join(curr))
            curr, tok = [p], n
        else:
            curr.append(p); tok += n
    if curr: chunks.append("\n\n".join(curr))
    return chunks
