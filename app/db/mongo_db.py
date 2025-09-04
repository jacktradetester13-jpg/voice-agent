from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
import os
from .jt_mongo_db import MongoConnectionManager

DB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("AGENT_DB_NAME")
DB_COLLECTIONS = ["conversations_thread", "conversation_thread"]

# class MongoConnectionManager:
#     def __init__(self, config: dict):
#         self.config = config
#         self.client = AsyncIOMotorClient(config['host'])
#         self.db = self.client[config['database']]

#     async def get_collection(self, name: str):
#         collection_names = await self.db.list_collection_names()
#         for collection in DB_COLLECTIONS:
#             if collection not in collection_names:
#                 await self.db.create_collection(collection)
#         return self.db[name]
    
# GLOBAL CONNECTION (non-business-specific)
class GlobalMongoModel:
    _db_connection: Optional[MongoConnectionManager] = None

    @classmethod
    def set_connection(cls, connection: MongoConnectionManager):
        cls._db_connection = connection

    @classmethod
    async def get_collection(cls, name: str):
        if cls._db_connection is None:
            raise Exception("Global database connection is not set.")
        return await cls._db_connection.get_collection(name)

async def setup_connection():
    global_config = {
        'host': DB_URI,
        'database': DB_NAME
    }
    # global_conn = AsyncIOMotorClient(global_config['host'])
    # db = global_conn[global_config['database']]
    print("Connected to local db")
    global_conn = MongoConnectionManager(global_config)
    GlobalMongoModel.set_connection(global_conn)
    return global_conn
