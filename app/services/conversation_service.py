from bson import ObjectId
import time
from fastapi import Request
from app.error_handling.error_handlers import (
    ResourceNotFoundError,
    DatabaseError,
    UserInputError
)

COLLECTION = "conversations_thread"
class ConversationService:
    async def create_new_conversation(request: Request, data: dict):
        try:
            
            db = request.state.db
            collection = await db.get_collection(COLLECTION)

            current_time = int(time.time() * 1000)
            conversation = {
                "id": str(ObjectId()),
                "title": data["title"],
                "created_at": current_time,
                "updated_at": current_time,
                "llm_model": data["llm_model"]
            }

            if hasattr(request.state, "business_id") and request.state.business_id:
                conversation["business_id"] = request.state.business_id

            await collection.insert_one(conversation)
            return conversation
        except UserInputError:
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to create conversation: {str(e)}")

    # async def update_thread_items(con_id: str, thread_id: str, delete_item=None):
    #     conversation = await ConversationModel.get(ObjectId(con_id))
    #     if conversation:
    #         if delete_item != None:
    #             if thread_id in conversation.thread_items:
    #                 conversation.thread_items.remove(thread_id)
    #             if len(conversation.thread_items) == 0:
    #                 await ConversationService.delete_conversation(con_id)
    #         else:
    #             conversation.thread_items.append(thread_id)
    #         await conversation.save()
    #         return conversation
    #     else:
    #         return {"error": "Conversation not found"}

    async def get_conversations(request: Request):
        try:
            db = request.state.db
            collection = await db.get_collection(COLLECTION)
            query_filter = {}
            if hasattr(request.state, "business_id") and request.state.business_id:
                query_filter["business_id"] = request.state.business_id

            all_conversations = await collection.find(
                query_filter,
                {"_id": 0}
            ).to_list(length=None)
            return all_conversations
        except Exception as e:
            raise DatabaseError(f"Failed to fetch conversations: {str(e)}")

    async def get_conversation_by_id(request: Request, con_id: str):
        try:
            
            db = request.state.db
            collection = await db.get_collection(COLLECTION)
            query_filter = {"id": con_id}
            if hasattr(request.state, "business_id") and request.state.business_id:
                query_filter["business_id"] = request.state.business_id
            conversation = await collection.find_one(
                query_filter,
                {"_id": 0}
            )
            
            if not conversation:
                raise ResourceNotFoundError("Conversation", con_id)
                
            return conversation
        except (UserInputError, ResourceNotFoundError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to fetch conversation: {str(e)}")
    
    async def delete_conversation(request: Request, con_id: str):
        try:
            
            db = request.state.db
            collection = await db.get_collection(COLLECTION)
            query_filter = {"id": con_id}
            if hasattr(request.state, "business_id") and request.state.business_id:
                query_filter["business_id"] = request.state.business_id
            
            # First check if conversation exists and belongs to the business
            conversation = await collection.find_one(
                query_filter,
                {"_id": 0}
            )
            
            if not conversation:
                raise ResourceNotFoundError("Conversation", con_id)
            
            # Delete all related thread items
            thread_collection = await db.get_collection("conversation_thread")
            filter = {"con_id": con_id}
            if hasattr(request.state, "business_id") and request.state.business_id:
                filter["business_id"] = request.state.business_id
            await thread_collection.delete_many(filter)
            
            # Delete the conversation
            await collection.delete_one(query_filter)
            
            return {"deleted": True}
        except (UserInputError, ResourceNotFoundError):
            raise
        except Exception as e:
            raise DatabaseError(f"Failed to delete conversation: {str(e)}")
