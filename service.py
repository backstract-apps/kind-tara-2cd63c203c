from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_boards(
    request: Request,
    db: Session,
):

    query = db.query(models.Boards)

    boards_all = query.all()
    boards_all = (
        [new_data.to_dict() for new_data in boards_all] if boards_all else boards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boards_all": boards_all},
    }
    return res


async def get_boards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Boards)
    query = query.filter(and_(models.Boards.id == id))

    boards_one = query.first()

    boards_one = (
        (boards_one.to_dict() if hasattr(boards_one, "to_dict") else vars(boards_one))
        if boards_one
        else boards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boards_one": boards_one},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """dDLvHMcuISKdYfiZLFxwDF3m6Qx2etw7KJC5BWPosEU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_workspaces(
    request: Request,
    db: Session,
):

    query = db.query(models.Workspaces)

    workspaces_all = query.all()
    workspaces_all = (
        [new_data.to_dict() for new_data in workspaces_all]
        if workspaces_all
        else workspaces_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_all": workspaces_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """dDLvHMcuISKdYfiZLFxwDF3m6Qx2etw7KJC5BWPosEU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_palettes(
    request: Request,
    db: Session,
):

    query = db.query(models.Palettes)

    palettes_all = query.all()
    palettes_all = (
        [new_data.to_dict() for new_data in palettes_all]
        if palettes_all
        else palettes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"palettes_all": palettes_all},
    }
    return res


async def get_palettes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Palettes)
    query = query.filter(and_(models.Palettes.id == id))

    palettes_one = query.first()

    palettes_one = (
        (
            palettes_one.to_dict()
            if hasattr(palettes_one, "to_dict")
            else vars(palettes_one)
        )
        if palettes_one
        else palettes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"palettes_one": palettes_one},
    }
    return res


async def post_palettes(
    request: Request,
    db: Session,
    raw_data: schemas.PostPalettes,
):
    board_id: Union[int, float] = raw_data.board_id
    image_id: Union[int, float] = raw_data.image_id
    colors: str = raw_data.colors
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "colors": colors,
        "board_id": board_id,
        "image_id": image_id,
        "created_at_dt": created_at_dt,
    }
    new_palettes = models.Palettes(**record_to_be_added)
    db.add(new_palettes)
    db.commit()
    db.refresh(new_palettes)
    palettes_inserted_record = new_palettes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"palettes_inserted_record": palettes_inserted_record},
    }
    return res


async def get_board_elements(
    request: Request,
    db: Session,
):

    query = db.query(models.BoardElements)

    board_elements_all = query.all()
    board_elements_all = (
        [new_data.to_dict() for new_data in board_elements_all]
        if board_elements_all
        else board_elements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_elements_all": board_elements_all},
    }
    return res


async def get_board_elements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BoardElements)
    query = query.filter(and_(models.BoardElements.id == id))

    board_elements_one = query.first()

    board_elements_one = (
        (
            board_elements_one.to_dict()
            if hasattr(board_elements_one, "to_dict")
            else vars(board_elements_one)
        )
        if board_elements_one
        else board_elements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_elements_one": board_elements_one},
    }
    return res


async def post_board_elements(
    request: Request,
    db: Session,
    raw_data: schemas.PostBoardElements,
):
    board_id: Union[int, float] = raw_data.board_id
    type: str = raw_data.type
    content_url: str = raw_data.content_url
    position_x: Union[int, float] = raw_data.position_x
    position_y: Union[int, float] = raw_data.position_y
    width: Union[int, float] = raw_data.width
    height: Union[int, float] = raw_data.height
    z_index: Union[int, float] = raw_data.z_index
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "type": type,
        "width": width,
        "height": height,
        "z_index": z_index,
        "board_id": board_id,
        "created_by": created_by,
        "position_x": position_x,
        "position_y": position_y,
        "content_url": content_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_board_elements = models.BoardElements(**record_to_be_added)
    db.add(new_board_elements)
    db.commit()
    db.refresh(new_board_elements)
    board_elements_inserted_record = new_board_elements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_elements_inserted_record": board_elements_inserted_record},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def get_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Reactions)

    reactions_all = query.all()
    reactions_all = (
        [new_data.to_dict() for new_data in reactions_all]
        if reactions_all
        else reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_all": reactions_all},
    }
    return res


async def get_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    reactions_one = query.first()

    reactions_one = (
        (
            reactions_one.to_dict()
            if hasattr(reactions_one, "to_dict")
            else vars(reactions_one)
        )
        if reactions_one
        else reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_one": reactions_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    username: str = raw_data.username
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "username": username,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    username: str = raw_data.username
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "username": username,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_workspaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Workspaces)
    query = query.filter(and_(models.Workspaces.id == id))

    workspaces_one = query.first()

    workspaces_one = (
        (
            workspaces_one.to_dict()
            if hasattr(workspaces_one, "to_dict")
            else vars(workspaces_one)
        )
        if workspaces_one
        else workspaces_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_one": workspaces_one},
    }
    return res


async def post_workspaces(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkspaces,
):
    name: str = raw_data.name
    owner_user_id: Union[int, float] = raw_data.owner_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "created_at_dt": created_at_dt,
        "owner_user_id": owner_user_id,
    }
    new_workspaces = models.Workspaces(**record_to_be_added)
    db.add(new_workspaces)
    db.commit()
    db.refresh(new_workspaces)
    workspaces_inserted_record = new_workspaces.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_inserted_record": workspaces_inserted_record},
    }
    return res


async def put_workspaces_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkspacesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    owner_user_id: Union[int, float] = raw_data.owner_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Workspaces)
    query = query.filter(and_(models.Workspaces.id == id))
    workspaces_edited_record = query.first()

    if workspaces_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "created_at_dt": created_at_dt,
            "owner_user_id": owner_user_id,
        }.items():
            setattr(workspaces_edited_record, key, value)

        db.commit()

        db.refresh(workspaces_edited_record)

        workspaces_edited_record = (
            workspaces_edited_record.to_dict()
            if hasattr(workspaces_edited_record, "to_dict")
            else vars(workspaces_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_edited_record": workspaces_edited_record},
    }
    return res


async def delete_workspaces_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Workspaces)
    query = query.filter(and_(models.Workspaces.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workspaces_deleted = record_to_delete.to_dict()
    else:
        workspaces_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workspaces_deleted": workspaces_deleted},
    }
    return res


async def post_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostReactions,
):
    comment_id: Union[int, float] = raw_data.comment_id
    user_id: Union[int, float] = raw_data.user_id
    emoji: str = raw_data.emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "emoji": emoji,
        "user_id": user_id,
        "comment_id": comment_id,
        "created_at_dt": created_at_dt,
    }
    new_reactions = models.Reactions(**record_to_be_added)
    db.add(new_reactions)
    db.commit()
    db.refresh(new_reactions)
    reactions_inserted_record = new_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_inserted_record": reactions_inserted_record},
    }
    return res


async def put_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReactionsId,
):
    id: str = raw_data.id
    comment_id: Union[int, float] = raw_data.comment_id
    user_id: Union[int, float] = raw_data.user_id
    emoji: str = raw_data.emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))
    reactions_edited_record = query.first()

    if reactions_edited_record:
        for key, value in {
            "id": id,
            "emoji": emoji,
            "user_id": user_id,
            "comment_id": comment_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(reactions_edited_record, key, value)

        db.commit()

        db.refresh(reactions_edited_record)

        reactions_edited_record = (
            reactions_edited_record.to_dict()
            if hasattr(reactions_edited_record, "to_dict")
            else vars(reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_edited_record": reactions_edited_record},
    }
    return res


async def delete_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reactions_deleted = record_to_delete.to_dict()
    else:
        reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_deleted": reactions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpKzAwM0BtYXlzb24uZGV2IiwgInVzZXJfaWQiOiAiMzc3YzhiNTY2Y2ZhNDk0YjljYjJiNTQ0YjdjOGQ0YTQiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiMzc3YzhiNTY2Y2ZhNDk0YjljYjJiNTQ0YjdjOGQ0YTQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE3NjI0NDksICJleHBpcnlfdGltZSI6IDE3ODE3NjI0NDl9rcmUUc_T1HoHR2zph2g6qfv4KK7hOjrHDeOQFyNZLYQNlwPkJuUZEk79nJn6XqWeYxlEseRTYNmnkkRSJNJtDg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_81673ec3dbd447399d616eecb816fc2a",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_board_memberships(
    request: Request,
    db: Session,
):

    query = db.query(models.BoardMemberships)

    board_memberships_all = query.all()
    board_memberships_all = (
        [new_data.to_dict() for new_data in board_memberships_all]
        if board_memberships_all
        else board_memberships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_memberships_all": board_memberships_all},
    }
    return res


async def get_board_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BoardMemberships)
    query = query.filter(and_(models.BoardMemberships.id == id))

    board_memberships_one = query.first()

    board_memberships_one = (
        (
            board_memberships_one.to_dict()
            if hasattr(board_memberships_one, "to_dict")
            else vars(board_memberships_one)
        )
        if board_memberships_one
        else board_memberships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_memberships_one": board_memberships_one},
    }
    return res


async def post_board_memberships(
    request: Request,
    db: Session,
    raw_data: schemas.PostBoardMemberships,
):
    user_id: Union[int, float] = raw_data.user_id
    board_id: Union[int, float] = raw_data.board_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "board_id": board_id,
        "joined_at_dt": joined_at_dt,
    }
    new_board_memberships = models.BoardMemberships(**record_to_be_added)
    db.add(new_board_memberships)
    db.commit()
    db.refresh(new_board_memberships)
    board_memberships_inserted_record = new_board_memberships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "board_memberships_inserted_record": board_memberships_inserted_record
        },
    }
    return res


async def put_board_memberships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBoardMembershipsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    board_id: Union[int, float] = raw_data.board_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.BoardMemberships)
    query = query.filter(and_(models.BoardMemberships.id == id))
    board_memberships_edited_record = query.first()

    if board_memberships_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "board_id": board_id,
            "joined_at_dt": joined_at_dt,
        }.items():
            setattr(board_memberships_edited_record, key, value)

        db.commit()

        db.refresh(board_memberships_edited_record)

        board_memberships_edited_record = (
            board_memberships_edited_record.to_dict()
            if hasattr(board_memberships_edited_record, "to_dict")
            else vars(board_memberships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_memberships_edited_record": board_memberships_edited_record},
    }
    return res


async def post_boards(
    request: Request,
    db: Session,
    raw_data: schemas.PostBoards,
):
    title: str = raw_data.title
    cover_image_url: str = raw_data.cover_image_url
    is_public: Union[int, float] = raw_data.is_public
    workspace_id: Union[int, float] = raw_data.workspace_id
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "is_public": is_public,
        "created_by": created_by,
        "workspace_id": workspace_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_boards = models.Boards(**record_to_be_added)
    db.add(new_boards)
    db.commit()
    db.refresh(new_boards)
    boards_inserted_record = new_boards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boards_inserted_record": boards_inserted_record},
    }
    return res


async def put_boards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBoardsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    cover_image_url: str = raw_data.cover_image_url
    is_public: Union[int, float] = raw_data.is_public
    workspace_id: Union[int, float] = raw_data.workspace_id
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Boards)
    query = query.filter(and_(models.Boards.id == id))
    boards_edited_record = query.first()

    if boards_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_public": is_public,
            "created_by": created_by,
            "workspace_id": workspace_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(boards_edited_record, key, value)

        db.commit()

        db.refresh(boards_edited_record)

        boards_edited_record = (
            boards_edited_record.to_dict()
            if hasattr(boards_edited_record, "to_dict")
            else vars(boards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boards_edited_record": boards_edited_record},
    }
    return res


async def delete_boards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Boards)
    query = query.filter(and_(models.Boards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        boards_deleted = record_to_delete.to_dict()
    else:
        boards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boards_deleted": boards_deleted},
    }
    return res


async def put_board_elements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBoardElementsId,
):
    id: str = raw_data.id
    board_id: Union[int, float] = raw_data.board_id
    type: str = raw_data.type
    content_url: str = raw_data.content_url
    position_x: Union[int, float] = raw_data.position_x
    position_y: Union[int, float] = raw_data.position_y
    width: Union[int, float] = raw_data.width
    height: Union[int, float] = raw_data.height
    z_index: Union[int, float] = raw_data.z_index
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.BoardElements)
    query = query.filter(and_(models.BoardElements.id == id))
    board_elements_edited_record = query.first()

    if board_elements_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "width": width,
            "height": height,
            "z_index": z_index,
            "board_id": board_id,
            "created_by": created_by,
            "position_x": position_x,
            "position_y": position_y,
            "content_url": content_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(board_elements_edited_record, key, value)

        db.commit()

        db.refresh(board_elements_edited_record)

        board_elements_edited_record = (
            board_elements_edited_record.to_dict()
            if hasattr(board_elements_edited_record, "to_dict")
            else vars(board_elements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_elements_edited_record": board_elements_edited_record},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    type: str = raw_data.type
    payload: str = raw_data.payload
    read: Union[int, float] = raw_data.read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "read": read,
        "type": type,
        "payload": payload,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    type: str = raw_data.type
    payload: str = raw_data.payload
    read: Union[int, float] = raw_data.read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "read": read,
            "type": type,
            "payload": payload,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def delete_board_elements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BoardElements)
    query = query.filter(and_(models.BoardElements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        board_elements_deleted = record_to_delete.to_dict()
    else:
        board_elements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_elements_deleted": board_elements_deleted},
    }
    return res


async def get_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.Comments)

    comments_all = query.all()
    comments_all = (
        [new_data.to_dict() for new_data in comments_all]
        if comments_all
        else comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_all": comments_all},
    }
    return res


async def get_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comments_one = query.first()

    comments_one = (
        (
            comments_one.to_dict()
            if hasattr(comments_one, "to_dict")
            else vars(comments_one)
        )
        if comments_one
        else comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_one": comments_one},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    board_element_id: Union[int, float] = raw_data.board_element_id
    author_id: Union[int, float] = raw_data.author_id
    body: str = raw_data.body
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "author_id": author_id,
        "created_at_dt": created_at_dt,
        "board_element_id": board_element_id,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    comments_inserted_record = new_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_inserted_record": comments_inserted_record},
    }
    return res


async def put_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentsId,
):
    id: str = raw_data.id
    board_element_id: Union[int, float] = raw_data.board_element_id
    author_id: Union[int, float] = raw_data.author_id
    body: str = raw_data.body
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))
    comments_edited_record = query.first()

    if comments_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "author_id": author_id,
            "created_at_dt": created_at_dt,
            "board_element_id": board_element_id,
        }.items():
            setattr(comments_edited_record, key, value)

        db.commit()

        db.refresh(comments_edited_record)

        comments_edited_record = (
            comments_edited_record.to_dict()
            if hasattr(comments_edited_record, "to_dict")
            else vars(comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_edited_record": comments_edited_record},
    }
    return res


async def put_palettes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPalettesId,
):
    id: str = raw_data.id
    board_id: Union[int, float] = raw_data.board_id
    image_id: Union[int, float] = raw_data.image_id
    colors: str = raw_data.colors
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Palettes)
    query = query.filter(and_(models.Palettes.id == id))
    palettes_edited_record = query.first()

    if palettes_edited_record:
        for key, value in {
            "id": id,
            "colors": colors,
            "board_id": board_id,
            "image_id": image_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(palettes_edited_record, key, value)

        db.commit()

        db.refresh(palettes_edited_record)

        palettes_edited_record = (
            palettes_edited_record.to_dict()
            if hasattr(palettes_edited_record, "to_dict")
            else vars(palettes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"palettes_edited_record": palettes_edited_record},
    }
    return res


async def delete_palettes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Palettes)
    query = query.filter(and_(models.Palettes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        palettes_deleted = record_to_delete.to_dict()
    else:
        palettes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"palettes_deleted": palettes_deleted},
    }
    return res


async def delete_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comments_deleted = record_to_delete.to_dict()
    else:
        comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_deleted": comments_deleted},
    }
    return res


async def delete_board_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BoardMemberships)
    query = query.filter(and_(models.BoardMemberships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        board_memberships_deleted = record_to_delete.to_dict()
    else:
        board_memberships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"board_memberships_deleted": board_memberships_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """dDLvHMcuISKdYfiZLFxwDF3m6Qx2etw7KJC5BWPosEU=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
