from .chat_message_service import chat_message
from langchain.memory import ConversationSummaryBufferMemory
from langchain.chains.conversation.base import ConversationChain
from .chat_message_service import chat_message
from typing import List

def get_memory(con_id, model, history: List = []):
      chat_memory = chat_message(con_id)
      memory = ConversationSummaryBufferMemory(
          llm=model,
          max_token_limit=100,
          return_messages=True,
          chat_memory=chat_memory
      )
      # if history and len(history):
          # for doc in history[-10:]:
          #     user_input = doc.user_input
          #     agent_output = doc.generated_output
          #     if user_input:
          #         memory.chat_memory.add_message(HumanMessage(content=user_input))
          #     if agent_output:
          #         memory.chat_memory.add_message(AIMessage(content=agent_output))
      
      conversation = ConversationChain(
          llm=model,
          memory=memory,
          verbose=True,
      )
      return conversation