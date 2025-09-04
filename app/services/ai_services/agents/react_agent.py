from ..models import GetLLMModel
from langgraph.prebuilt import create_react_agent
from langchain_core.messages.ai import AIMessage

def get_ai_response(state, system_prompt: str, query: str, tools=[]):
  llm = GetLLMModel.get_llm_model(state["llm_model"])
  agent = create_react_agent(
      model=llm,
      tools=tools,
      state_modifier=system_prompt
  )
  state_msg = {"messages": query + '\n' + (state.get("prompt") or state.get("user_input"))}
  response = agent.invoke(state_msg)
  messages = response.get("messages")
  ai_messages = [message.content for message in messages if isinstance(message, AIMessage)]
  return ai_messages[-1]