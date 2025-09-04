from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
from dotenv import load_dotenv
import os

load_dotenv()

DB_CONNECTION = os.getenv("DB_CONNECTION")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_COLLECTIONS = ["conversations_thread", "conversation_thread"]

class MongoConnectionManager:
    def __init__(self, config: dict):
        self.config = config
        self.client = AsyncIOMotorClient(config['host'])
        self.db = self.client[config['database']]

    async def get_collection(self, name: str):
        collection_names = await self.db.list_collection_names()
        for collection in DB_COLLECTIONS:
            if collection not in collection_names:
                await self.db.create_collection(collection)
        return self.db[name]

class MongoModel:
    _db_connection: Optional[MongoConnectionManager] = None

    @classmethod
    def set_connection(cls, connection: MongoConnectionManager):
        cls._db_connection = connection

    @classmethod
    async def get_collection(cls, name: str):
        if cls._db_connection is None:
            raise Exception("Database connection is not set.")
        return await cls._db_connection.get_collection(name)

async def setup_business_connection(business_id):
    initial_config = {
        'host': DB_CONNECTION + "://" + DB_HOST + ":" + DB_PORT,
        'database': DB_NAME
    }
    
    global_conn = AsyncIOMotorClient(initial_config['host'])
    
    try:
      await global_conn.admin.command('ping')
      print("Successfully connected to MongoDB!")
    except Exception as e:
      print(e)
    
    db = global_conn[initial_config['database']]
    configs_collection = db['configs']
    business_config = await configs_collection.find_one({'business_id': business_id})
    if not business_config:
        raise Exception(f"Business config not found for ID: {business_id}")

    # Create new connection using the business-specific DB
    business_db_name = business_config['db_name']
    business_config = {
        'host': initial_config['host'],
        'database': business_db_name
    }

    business_conn = MongoConnectionManager(business_config)
    MongoModel.set_connection(business_conn)

    # Access database connection globally
    return business_conn

    # actions_collection = MongoModel.get_collection('actions')
    # actions = await actions_collection.find().to_list(length=10)
    # print(actions)

