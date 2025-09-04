from fastapi import HTTPException, Request
from .agents_service import generate_content
from .conversation_service import ConversationService
from app.error_handling import validate_user_input
from fastapi.responses import JSONResponse
import time
from bson import ObjectId

REQUIRED_FIELDS = ["user_input", "agents_prompt", "llm_model"]
COLLECTION = "conversation_thread"
class ConversationThreadService:
    async def insert_thread_item(request: Request, con: dict, con_id=None):
        # db = request.state.db
        # collection = await db.get_collection(COLLECTION)
        try:
            validate_user_input(con["payload"], REQUIRED_FIELDS)
            if (con_id):
                    con["payload"]["con_id"] = con_id
                    # con["payload"]["history"] = await ConversationThreadService.get_thread_per_conversation(con_id)
            data = generate_content(con)
            # current_time = int(time.time() * 1000)
            # data["created_at"] = current_time
            # data["updated_at"] = current_time
            # data["type"] = int(con.get("type", 0))
            # data["favorite"] = con.get("favorite", 0)
            # data["isPost"] = False
            # data["priority"] = int(con.get("priority", 0))
            # data["id"] = str(ObjectId())
            
            # if con_id == None:
            #     try:
            #         con = await ConversationService.create_new_conversation(request, data)
            #     except Exception as e:
            #         print(f"Saving con: {e}")
            #     con_id = str(con["id"])
            # data["con_id"] = con_id
            # try:
            #     data.pop("prompt", None)
            #     thread_item = await collection.insert_one(data)
            #     inserted_con = await collection.find_one({"_id": thread_item.inserted_id}, {"_id": 0})
            # except Exception as e:
            #     print(f"Saving thread: {e}")
            # updated_thread = await ConversationService.update_thread_items(con_id, str(thread_item.id))
            response = {
                "output": data["generated_output"],
                "title": data["title"]
            }

            if data.get('social_media_response'):
               response["social_media_response"] = data["social_media_response"]
            return response
        except Exception as e:
            print(f"Saving failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def get_thread_per_conversation(request: Request, con_id: str):
        db = request.state.db
        collection = await db.get_collection(COLLECTION)
        thread_items = await collection.find({"con_id": con_id}, {"_id": 0}).to_list()
        return thread_items
    
    async def get_thread_item(request: Request, thread_id: str):
        db = request.state.db
        collection = await db.get_collection(COLLECTION)
        thread_item = await collection.find({"id": thread_id}, {"_id": 0}).to_list()
        return thread_item
    
    async def update_thread_item(request: Request, thread_id: str, con: dict):
        db = request.state.db
        collection = await db.get_collection(COLLECTION)
        validate_user_input(con["payload"], REQUIRED_FIELDS)
        updated_thread = generate_content(con)
        thread = await collection.find_one({"id": thread_id}, {"_id": 0})
        thread.pop("prompt", None)
        if thread:
            restricted_keys = {"_id", "id", "con_id"}
            update_keys = {key: value for key, value in updated_thread.items() if key not in restricted_keys}

            update_keys["updated_at"] = int(time.time() * 1000)

            await collection.update_one(
                {"id": thread_id},
                {"$set": update_keys}
            )
            updated_doc = await collection.find_one({"id": thread_id}, {"_id": 0})
            return {"thread_item": updated_doc}
        else:
            return {"error": "Thread not found"}
    
    async def delete_thread_item(request: Request, thread_id: str):
        db = request.state.db
        collection = await db.get_collection(COLLECTION)
        try:
            result = await collection.delete_one({"id": thread_id})
            if result.deleted_count > 0:
                return {"deleted": True}
            else:
                return {"deleted": False, "error": "Thread not found"}
        except Exception as e:
            return {"deleted": False}
