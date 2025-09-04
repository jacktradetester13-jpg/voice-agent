from fastapi import APIRouter, status, HTTPException, Request, WebSocket, WebSocketDisconnect
from typing import Optional, Dict, Any
from app.services import ConversationThreadService, ConversationService
from app.error_handling import ErrorResponse, handle_service_errors
from app.constants.error_messages import ErrorMessages
import json, requests

router = APIRouter(
    prefix="/content",
    tags=["Content Generation"],
    responses={
        400: {"model": ErrorResponse, "description": ErrorMessages.INVALID_REQUEST_DATA},
        500: {"model": ErrorResponse, "description": ErrorMessages.INTERNAL_SERVER_ERROR}
    }
)

@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate(
    request: Request,
    con_id: Optional[str] = None
):
    """
    Generate new content and create a thread item
    """
    body = json.loads(await request.body())
    if not body["payload"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorMessages.PAYLOAD_REQUIRED
        )

    result = await handle_service_errors(
        ConversationThreadService.insert_thread_item(request, body, con_id)
    )

    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["error"]
        )

    return result

@router.get(
    "/conversations",
    status_code=status.HTTP_200_OK
)
async def get_conversations(request: Request):
    """
    Get list of all conversations
    """
    output = await handle_service_errors(
        ConversationService.get_conversations(request)
    )

    return {
        "result": output
    }

    # return await ConversationService.get_conversations(request)

@router.get(
    "/thread/{thread_id}",
    status_code=status.HTTP_200_OK
)
async def get_thread(request: Request, thread_id: str):
    """
    Get list of all conversations
    """
    output = await handle_service_errors(ConversationThreadService.get_thread_item(request, thread_id))
    return {"result": output}

@router.get(
    "/conversations/{con_id}/threads",
    # response_model=List,
    status_code=status.HTTP_200_OK,
    responses={
        404: {"model": ErrorResponse, "description": ErrorMessages.CONVERSATION_NOT_FOUND}
    }
)
async def get_con_thread(request: Request, con_id: str):
    """
    Get thread items for a specific conversation
    """
    # validate_object_id(con_id, "conversation")
    
    result = await handle_service_errors(
        ConversationThreadService.get_thread_per_conversation(request, con_id)
    )

    # result = await ConversationThreadService.get_thread_per_conversation(request, con_id)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ErrorMessages.CONVERSATION_NOT_FOUND
        )
    
    return {"result": result}

@router.put(
    "/threads/{thread_id}",
    # response_model=ThreadResponse,
    status_code=status.HTTP_200_OK,
    responses={
        404: {"model": ErrorResponse, "description": ErrorMessages.THREAD_NOT_FOUND}
    }
)
async def update_thread(request: Request, thread_id: str, updated_item: Dict[str, Any]):
    """
    Update a specific thread item
    """
    # validate_object_id(thread_id, "thread")
    
    if not updated_item:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorMessages.UPDATE_DATA_REQUIRED
        )
    
    result = await handle_service_errors(
        ConversationThreadService.update_thread_item(request, thread_id, updated_item)
    )

    # result = await ConversationThreadService.update_thread_item(request, thread_id, updated_item)
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["error"]
        )
    
    return {"result": result}

@router.delete(
    "/conversations/threads/{thread_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": ErrorMessages.THREAD_NOT_FOUND}
    }
)
async def delete_thread(request: Request, thread_id: str):
    """
    Delete a specific thread item
    """
    # validate_object_id(thread_id, "thread")
    # validate_object_id(con_id, "conversation")
    
    return await handle_service_errors(
        ConversationThreadService.delete_thread_item(request, thread_id)
    )

@router.delete(
    "/conversations/{con_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": ErrorMessages.CONVERSATION_NOT_FOUND}
    }
)
async def delete_conversation(request: Request, con_id: str):
    """
    Delete an entire conversation and its thread items
    """
    # validate_object_id(con_id, "conversation")
    
    return await handle_service_errors(
        ConversationService.delete_conversation(request, con_id)
    )

    # return await ConversationService.delete_conversation(request, con_id)

# @router.websocket("/ws/audio")
# async def websocket_endpoint(websocket: WebSocket):
#     await websocket.accept()
#     audio_buffer = b""

#     try:
#         while True:
#             data = await websocket.receive_bytes()
#             audio_buffer += data

#             if len(audio_buffer) > 32000:
#                 audio_reply = await conversational_ai(audio_buffer)
#                 print(audio_reply)
#                 audio_buffer = b""

#                 if audio_reply:
#                     await websocket.send_bytes(audio_reply)

#     except Exception as e:
#         print("WebSocket closed:", e)
#         await websocket.close()