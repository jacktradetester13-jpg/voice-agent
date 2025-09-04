from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
import json, re

llm = ChatOpenAI(model="gpt-4o", temperature=0)

@tool
def auto_categorization(email: str, categorization: list) -> dict:
  """
  Categorize an email.
  """
  prompt = f"""
  Given the following email, categorize it into one of the following categories:
  {categorization}

  Email:
  {email}

  Respond with a JSON object: {{ "category": "selected category name", "priority": "Low", "next_step": "Review" }}
  """
  response = llm.invoke(prompt)
  response_text = response.content.strip()
  try:
      result = json.loads(response_text)
  except json.JSONDecodeError:
      result = {"category": "Uncategorized"}
  return result

@tool
def data_extraction(email: str) -> dict:
  """
  Extracts contact information from an email.
  """
  prompt = f'''
  Extract contact info from the email body. Make sure to analyze data corresponding to "To:" and "Cc:" headers. Avoid duplicate contacts. Present the available data in the following JSON format:

  {{
    "contacts": [
      {{
        "firstName": "VALUE",
        "middleName": "VALUE",
        "lastName": "VALUE",
        "email": [{{"type": "office", "id": "adc@xyz.com"}}],
        "phone": [{{"type": "value", "phone": "value", "countryCode": "value", "callingCode": "value"}}],
        "website": ["VALUE"]
      }}
    ]
  }}

  Do not add anything to the response except for JSON data.

  Email:
  {email}
  '''
  response = llm.invoke(prompt)
  response_text = response.content.strip()
  clean_text = re.sub(r"^```(?:json)?|```$", "", response_text.strip(), flags=re.MULTILINE)

  try:
      parsed_data = json.loads(clean_text)
      print("Parsed JSON:")
      print(json.dumps(parsed_data, indent=2))
  except json.JSONDecodeError as e:
      print("Failed to parse JSON:", e)
      print("Raw LLM output:")
      print(response_text)
  return parsed_data

@tool
def generate_auto_reply(email: str) -> dict:
  '''
  Generate reply for the email
  '''
  prompt = f'''
  Generate a reply email based strictly on the content of the original email, maintaining the same context and without making any assumptions or adding external information.

  Email:
  {email}
  '''
  response = llm.invoke(prompt)
  return {'reply': response.content.strip()}