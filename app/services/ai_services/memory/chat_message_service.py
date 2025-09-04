from langchain_mongodb.chat_message_histories import MongoDBChatMessageHistory
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("DB_NAME")

def chat_message(con_id: str):
    memory = MongoDBChatMessageHistory(
        session_id=con_id,
        connection_string=MONGO_URI,
        database_name=DB_NAME,
        collection_name="conversation_thread",
    )
    return memory