from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph_supervisor import create_supervisor
from ..state import ContentState
from ..tools import auto_categorization, data_extraction, generate_auto_reply

import json, ast

llm = ChatOpenAI(model="gpt-4o", temperature=0)

class JTAgents:
  
  auto_categorization_agent = create_react_agent(
    model=llm,
    tools=[auto_categorization],
    prompt="You are an email categorization assistant. Categorize emails into one of the provided categories.",
    name="auto_categorization_assitant"
  )

  data_extraction_agent = create_react_agent(
    model=llm,
    tools=[data_extraction],
    prompt="You are a contact info extraction assistant. Extract contact details from the email.",
    name="data_extraction_agent"
  )

  reply_email_generation_agent = create_react_agent(
    model=llm,
    tools=[generate_auto_reply],
    prompt="You are a email reply generation agent. Generate a reply email based strictly on the content of the original email.",
    name="reply_email_generation"
  )

  supervisor = create_supervisor(
    agents=[auto_categorization_agent, data_extraction_agent, reply_email_generation_agent],
    model=llm,
    output_mode="last_message",
    prompt="""
    You manage two agents:
    1. Auto Categorization Agent - categorize the email based on user-provided categories.
    2. Data Extraction Agent - extract name, email, phone, and company from the email.

    Assign tasks to the appropriate agent(s) and gather the results.
    Use these agents as needed. Do NOT include any of their individual outputs in your final response to the user. Only return your final json based on the agents' work.

    All intermediate steps should remain internal.
    Respond strictly in this JSON format:
    {
      "category_result": {
        "category": {"id": "", "category_name": ""},
        "priority": "...",
        "next_step": "..."
      },
      "contact_result": {
        "contacts": [...]
      },
      "reply": ""
    }
    """
    ).compile()
  
  @staticmethod
  def supervisor_agent(state: ContentState) -> ContentState:
    print(state["agents_prompt"])
    parsed_input = state["agents_prompt"]["supervisor_agent"]["input"]
    for chunk in JTAgents.supervisor.stream(
        {
            "messages": [
                {
                    "role": "user",
                    "content": json.dumps(parsed_input, indent=2)
                }
            ]
        }
    ):
      response = getattr(chunk, "content", str(chunk))
    
    state["prompt"] = str(chunk)
    print(state["prompt"])
    state["visited_agents"].append("supervisor_agent")
    return state
