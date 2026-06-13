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

    secret_key = """SZo66WPWIbwdXrTDDi0VQ14ezoo_jaurk3uf_YzXI9w="""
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


async def get_pages(
    request: Request,
    db: Session,
):

    query = db.query(models.Pages)

    pages_all = query.all()
    pages_all = (
        [new_data.to_dict() for new_data in pages_all] if pages_all else pages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pages_all": pages_all},
    }
    return res


async def get_pages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Pages)
    query = query.filter(and_(models.Pages.id == id))

    pages_one = query.first()

    pages_one = (
        (pages_one.to_dict() if hasattr(pages_one, "to_dict") else vars(pages_one))
        if pages_one
        else pages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pages_one": pages_one},
    }
    return res


async def get_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.Documents)

    documents_all = query.all()
    documents_all = (
        [new_data.to_dict() for new_data in documents_all]
        if documents_all
        else documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_all": documents_all},
    }
    return res


async def get_cloud_sync_configs(
    request: Request,
    db: Session,
):

    query = db.query(models.CloudSyncConfigs)

    cloud_sync_configs_all = query.all()
    cloud_sync_configs_all = (
        [new_data.to_dict() for new_data in cloud_sync_configs_all]
        if cloud_sync_configs_all
        else cloud_sync_configs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cloud_sync_configs_all": cloud_sync_configs_all},
    }
    return res


async def post_pages(
    request: Request,
    db: Session,
    raw_data: schemas.PostPages,
):
    document_id: Union[int, float] = raw_data.document_id
    page_number: Union[int, float] = raw_data.page_number
    original_image_url: str = raw_data.original_image_url
    enhanced_image_url: str = raw_data.enhanced_image_url
    ocr_text: str = raw_data.ocr_text
    ocr_language: str = raw_data.ocr_language
    filter_applied: str = raw_data.filter_applied
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ocr_text": ocr_text,
        "document_id": document_id,
        "page_number": page_number,
        "ocr_language": ocr_language,
        "created_at_dt": created_at_dt,
        "filter_applied": filter_applied,
        "enhanced_image_url": enhanced_image_url,
        "original_image_url": original_image_url,
    }
    new_pages = models.Pages(**record_to_be_added)
    db.add(new_pages)
    db.commit()
    db.refresh(new_pages)
    pages_inserted_record = new_pages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pages_inserted_record": pages_inserted_record},
    }
    return res


async def get_folders(
    request: Request,
    db: Session,
):

    query = db.query(models.Folders)

    folders_all = query.all()
    folders_all = (
        [new_data.to_dict() for new_data in folders_all] if folders_all else folders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"folders_all": folders_all},
    }
    return res


async def get_folders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Folders)
    query = query.filter(and_(models.Folders.id == id))

    folders_one = query.first()

    folders_one = (
        (
            folders_one.to_dict()
            if hasattr(folders_one, "to_dict")
            else vars(folders_one)
        )
        if folders_one
        else folders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"folders_one": folders_one},
    }
    return res


async def put_pages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPagesId,
):
    id: str = raw_data.id
    document_id: Union[int, float] = raw_data.document_id
    page_number: Union[int, float] = raw_data.page_number
    original_image_url: str = raw_data.original_image_url
    enhanced_image_url: str = raw_data.enhanced_image_url
    ocr_text: str = raw_data.ocr_text
    ocr_language: str = raw_data.ocr_language
    filter_applied: str = raw_data.filter_applied
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Pages)
    query = query.filter(and_(models.Pages.id == id))
    pages_edited_record = query.first()

    if pages_edited_record:
        for key, value in {
            "id": id,
            "ocr_text": ocr_text,
            "document_id": document_id,
            "page_number": page_number,
            "ocr_language": ocr_language,
            "created_at_dt": created_at_dt,
            "filter_applied": filter_applied,
            "enhanced_image_url": enhanced_image_url,
            "original_image_url": original_image_url,
        }.items():
            setattr(pages_edited_record, key, value)

        db.commit()

        db.refresh(pages_edited_record)

        pages_edited_record = (
            pages_edited_record.to_dict()
            if hasattr(pages_edited_record, "to_dict")
            else vars(pages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pages_edited_record": pages_edited_record},
    }
    return res


async def delete_pages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Pages)
    query = query.filter(and_(models.Pages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pages_deleted = record_to_delete.to_dict()
    else:
        pages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pages_deleted": pages_deleted},
    }
    return res


async def get_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))

    documents_one = query.first()

    documents_one = (
        (
            documents_one.to_dict()
            if hasattr(documents_one, "to_dict")
            else vars(documents_one)
        )
        if documents_one
        else documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_one": documents_one},
    }
    return res


async def post_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostDocuments,
):
    user_id: Union[int, float] = raw_data.user_id
    folder_id: Union[int, float] = raw_data.folder_id
    title: str = raw_data.title
    page_count: Union[int, float] = raw_data.page_count
    status: str = raw_data.status
    thumbnail_url: str = raw_data.thumbnail_url
    tags: str = raw_data.tags
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tags": tags,
        "title": title,
        "status": status,
        "user_id": user_id,
        "folder_id": folder_id,
        "page_count": page_count,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "updated_at_dt": updated_at_dt,
    }
    new_documents = models.Documents(**record_to_be_added)
    db.add(new_documents)
    db.commit()
    db.refresh(new_documents)
    documents_inserted_record = new_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_inserted_record": documents_inserted_record},
    }
    return res


async def put_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDocumentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    folder_id: Union[int, float] = raw_data.folder_id
    title: str = raw_data.title
    page_count: Union[int, float] = raw_data.page_count
    status: str = raw_data.status
    thumbnail_url: str = raw_data.thumbnail_url
    tags: str = raw_data.tags
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))
    documents_edited_record = query.first()

    if documents_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "title": title,
            "status": status,
            "user_id": user_id,
            "folder_id": folder_id,
            "page_count": page_count,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(documents_edited_record, key, value)

        db.commit()

        db.refresh(documents_edited_record)

        documents_edited_record = (
            documents_edited_record.to_dict()
            if hasattr(documents_edited_record, "to_dict")
            else vars(documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_edited_record": documents_edited_record},
    }
    return res


async def delete_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        documents_deleted = record_to_delete.to_dict()
    else:
        documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_deleted": documents_deleted},
    }
    return res


async def get_cloud_sync_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CloudSyncConfigs)
    query = query.filter(and_(models.CloudSyncConfigs.id == id))

    cloud_sync_configs_one = query.first()

    cloud_sync_configs_one = (
        (
            cloud_sync_configs_one.to_dict()
            if hasattr(cloud_sync_configs_one, "to_dict")
            else vars(cloud_sync_configs_one)
        )
        if cloud_sync_configs_one
        else cloud_sync_configs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cloud_sync_configs_one": cloud_sync_configs_one},
    }
    return res


async def post_cloud_sync_configs(
    request: Request,
    db: Session,
    raw_data: schemas.PostCloudSyncConfigs,
):
    user_id: Union[int, float] = raw_data.user_id
    provider: str = raw_data.provider
    access_token: str = raw_data.access_token
    refresh_token: str = raw_data.refresh_token
    token_expires_at_dt: str = convert_to_datetime(raw_data.token_expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "provider": provider,
        "is_active": is_active,
        "access_token": access_token,
        "created_at_dt": created_at_dt,
        "refresh_token": refresh_token,
        "updated_at_dt": updated_at_dt,
        "token_expires_at_dt": token_expires_at_dt,
    }
    new_cloud_sync_configs = models.CloudSyncConfigs(**record_to_be_added)
    db.add(new_cloud_sync_configs)
    db.commit()
    db.refresh(new_cloud_sync_configs)
    cloud_sync_configs_inserted_record = new_cloud_sync_configs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cloud_sync_configs_inserted_record": cloud_sync_configs_inserted_record
        },
    }
    return res


async def put_cloud_sync_configs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCloudSyncConfigsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    provider: str = raw_data.provider
    access_token: str = raw_data.access_token
    refresh_token: str = raw_data.refresh_token
    token_expires_at_dt: str = convert_to_datetime(raw_data.token_expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CloudSyncConfigs)
    query = query.filter(and_(models.CloudSyncConfigs.id == id))
    cloud_sync_configs_edited_record = query.first()

    if cloud_sync_configs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "provider": provider,
            "is_active": is_active,
            "access_token": access_token,
            "created_at_dt": created_at_dt,
            "refresh_token": refresh_token,
            "updated_at_dt": updated_at_dt,
            "token_expires_at_dt": token_expires_at_dt,
        }.items():
            setattr(cloud_sync_configs_edited_record, key, value)

        db.commit()

        db.refresh(cloud_sync_configs_edited_record)

        cloud_sync_configs_edited_record = (
            cloud_sync_configs_edited_record.to_dict()
            if hasattr(cloud_sync_configs_edited_record, "to_dict")
            else vars(cloud_sync_configs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cloud_sync_configs_edited_record": cloud_sync_configs_edited_record},
    }
    return res


async def delete_cloud_sync_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CloudSyncConfigs)
    query = query.filter(and_(models.CloudSyncConfigs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cloud_sync_configs_deleted = record_to_delete.to_dict()
    else:
        cloud_sync_configs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cloud_sync_configs_deleted": cloud_sync_configs_deleted},
    }
    return res


async def post_folders(
    request: Request,
    db: Session,
    raw_data: schemas.PostFolders,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color: str = raw_data.color
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "color": color,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_folders = models.Folders(**record_to_be_added)
    db.add(new_folders)
    db.commit()
    db.refresh(new_folders)
    folders_inserted_record = new_folders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"folders_inserted_record": folders_inserted_record},
    }
    return res


async def put_folders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFoldersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color: str = raw_data.color
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Folders)
    query = query.filter(and_(models.Folders.id == id))
    folders_edited_record = query.first()

    if folders_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "color": color,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(folders_edited_record, key, value)

        db.commit()

        db.refresh(folders_edited_record)

        folders_edited_record = (
            folders_edited_record.to_dict()
            if hasattr(folders_edited_record, "to_dict")
            else vars(folders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"folders_edited_record": folders_edited_record},
    }
    return res


async def delete_folders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Folders)
    query = query.filter(and_(models.Folders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        folders_deleted = record_to_delete.to_dict()
    else:
        folders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"folders_deleted": folders_deleted},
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


async def get_exports(
    request: Request,
    db: Session,
):

    query = db.query(models.Exports)

    exports_all = query.all()
    exports_all = (
        [new_data.to_dict() for new_data in exports_all] if exports_all else exports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exports_all": exports_all},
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
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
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


async def get_document_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.DocumentTags)

    document_tags_all = query.all()
    document_tags_all = (
        [new_data.to_dict() for new_data in document_tags_all]
        if document_tags_all
        else document_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"document_tags_all": document_tags_all},
    }
    return res


async def get_user_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPreferences)

    user_preferences_all = query.all()
    user_preferences_all = (
        [new_data.to_dict() for new_data in user_preferences_all]
        if user_preferences_all
        else user_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_all": user_preferences_all},
    }
    return res


async def get_scan_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.ScanSessions)

    scan_sessions_all = query.all()
    scan_sessions_all = (
        [new_data.to_dict() for new_data in scan_sessions_all]
        if scan_sessions_all
        else scan_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_sessions_all": scan_sessions_all},
    }
    return res


async def get_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    user_preferences_one = query.first()

    user_preferences_one = (
        (
            user_preferences_one.to_dict()
            if hasattr(user_preferences_one, "to_dict")
            else vars(user_preferences_one)
        )
        if user_preferences_one
        else user_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_one": user_preferences_one},
    }
    return res


async def get_scan_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScanSessions)
    query = query.filter(and_(models.ScanSessions.id == id))

    scan_sessions_one = query.first()

    scan_sessions_one = (
        (
            scan_sessions_one.to_dict()
            if hasattr(scan_sessions_one, "to_dict")
            else vars(scan_sessions_one)
        )
        if scan_sessions_one
        else scan_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_sessions_one": scan_sessions_one},
    }
    return res


async def post_user_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    default_export_format: str = raw_data.default_export_format
    ocr_language: str = raw_data.ocr_language
    dark_mode: Union[int, float] = raw_data.dark_mode
    cloud_sync_enabled: Union[int, float] = raw_data.cloud_sync_enabled
    local_processing_only: Union[int, float] = raw_data.local_processing_only
    subscription_tier: str = raw_data.subscription_tier
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "dark_mode": dark_mode,
        "ocr_language": ocr_language,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "subscription_tier": subscription_tier,
        "cloud_sync_enabled": cloud_sync_enabled,
        "default_export_format": default_export_format,
        "local_processing_only": local_processing_only,
    }
    new_user_preferences = models.UserPreferences(**record_to_be_added)
    db.add(new_user_preferences)
    db.commit()
    db.refresh(new_user_preferences)
    user_preferences_inserted_record = new_user_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_inserted_record": user_preferences_inserted_record},
    }
    return res


async def get_document_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DocumentTags)
    query = query.filter(and_(models.DocumentTags.id == id))

    document_tags_one = query.first()

    document_tags_one = (
        (
            document_tags_one.to_dict()
            if hasattr(document_tags_one, "to_dict")
            else vars(document_tags_one)
        )
        if document_tags_one
        else document_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"document_tags_one": document_tags_one},
    }
    return res


async def post_document_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostDocumentTags,
):
    document_id: Union[int, float] = raw_data.document_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tag_name": tag_name,
        "document_id": document_id,
        "created_at_dt": created_at_dt,
    }
    new_document_tags = models.DocumentTags(**record_to_be_added)
    db.add(new_document_tags)
    db.commit()
    db.refresh(new_document_tags)
    document_tags_inserted_record = new_document_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"document_tags_inserted_record": document_tags_inserted_record},
    }
    return res


async def put_document_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDocumentTagsId,
):
    id: str = raw_data.id
    document_id: Union[int, float] = raw_data.document_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DocumentTags)
    query = query.filter(and_(models.DocumentTags.id == id))
    document_tags_edited_record = query.first()

    if document_tags_edited_record:
        for key, value in {
            "id": id,
            "tag_name": tag_name,
            "document_id": document_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(document_tags_edited_record, key, value)

        db.commit()

        db.refresh(document_tags_edited_record)

        document_tags_edited_record = (
            document_tags_edited_record.to_dict()
            if hasattr(document_tags_edited_record, "to_dict")
            else vars(document_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"document_tags_edited_record": document_tags_edited_record},
    }
    return res


async def delete_document_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DocumentTags)
    query = query.filter(and_(models.DocumentTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        document_tags_deleted = record_to_delete.to_dict()
    else:
        document_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"document_tags_deleted": document_tags_deleted},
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

    secret_key = """SZo66WPWIbwdXrTDDi0VQ14ezoo_jaurk3uf_YzXI9w="""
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


async def get_exports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Exports)
    query = query.filter(and_(models.Exports.id == id))

    exports_one = query.first()

    exports_one = (
        (
            exports_one.to_dict()
            if hasattr(exports_one, "to_dict")
            else vars(exports_one)
        )
        if exports_one
        else exports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exports_one": exports_one},
    }
    return res


async def post_exports(
    request: Request,
    db: Session,
    raw_data: schemas.PostExports,
):
    document_id: Union[int, float] = raw_data.document_id
    format: str = raw_data.format
    file_name: str = raw_data.file_name
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    quality_setting: str = raw_data.quality_setting
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "format": format,
        "status": status,
        "file_name": file_name,
        "document_id": document_id,
        "created_at_dt": created_at_dt,
        "file_size_bytes": file_size_bytes,
        "quality_setting": quality_setting,
    }
    new_exports = models.Exports(**record_to_be_added)
    db.add(new_exports)
    db.commit()
    db.refresh(new_exports)
    exports_inserted_record = new_exports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exports_inserted_record": exports_inserted_record},
    }
    return res


async def put_exports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExportsId,
):
    id: str = raw_data.id
    document_id: Union[int, float] = raw_data.document_id
    format: str = raw_data.format
    file_name: str = raw_data.file_name
    file_size_bytes: Union[int, float] = raw_data.file_size_bytes
    quality_setting: str = raw_data.quality_setting
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Exports)
    query = query.filter(and_(models.Exports.id == id))
    exports_edited_record = query.first()

    if exports_edited_record:
        for key, value in {
            "id": id,
            "format": format,
            "status": status,
            "file_name": file_name,
            "document_id": document_id,
            "created_at_dt": created_at_dt,
            "file_size_bytes": file_size_bytes,
            "quality_setting": quality_setting,
        }.items():
            setattr(exports_edited_record, key, value)

        db.commit()

        db.refresh(exports_edited_record)

        exports_edited_record = (
            exports_edited_record.to_dict()
            if hasattr(exports_edited_record, "to_dict")
            else vars(exports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exports_edited_record": exports_edited_record},
    }
    return res


async def delete_exports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Exports)
    query = query.filter(and_(models.Exports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        exports_deleted = record_to_delete.to_dict()
    else:
        exports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exports_deleted": exports_deleted},
    }
    return res


async def put_user_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    default_export_format: str = raw_data.default_export_format
    ocr_language: str = raw_data.ocr_language
    dark_mode: Union[int, float] = raw_data.dark_mode
    cloud_sync_enabled: Union[int, float] = raw_data.cloud_sync_enabled
    local_processing_only: Union[int, float] = raw_data.local_processing_only
    subscription_tier: str = raw_data.subscription_tier
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))
    user_preferences_edited_record = query.first()

    if user_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "dark_mode": dark_mode,
            "ocr_language": ocr_language,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "subscription_tier": subscription_tier,
            "cloud_sync_enabled": cloud_sync_enabled,
            "default_export_format": default_export_format,
            "local_processing_only": local_processing_only,
        }.items():
            setattr(user_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_preferences_edited_record)

        user_preferences_edited_record = (
            user_preferences_edited_record.to_dict()
            if hasattr(user_preferences_edited_record, "to_dict")
            else vars(user_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_edited_record": user_preferences_edited_record},
    }
    return res


async def delete_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_preferences_deleted = record_to_delete.to_dict()
    else:
        user_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_deleted": user_preferences_deleted},
    }
    return res


async def post_scan_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostScanSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    document_id: Union[int, float] = raw_data.document_id
    status: str = raw_data.status
    page_count: Union[int, float] = raw_data.page_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "page_count": page_count,
        "document_id": document_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_scan_sessions = models.ScanSessions(**record_to_be_added)
    db.add(new_scan_sessions)
    db.commit()
    db.refresh(new_scan_sessions)
    scan_sessions_inserted_record = new_scan_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_sessions_inserted_record": scan_sessions_inserted_record},
    }
    return res


async def put_scan_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScanSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    document_id: Union[int, float] = raw_data.document_id
    status: str = raw_data.status
    page_count: Union[int, float] = raw_data.page_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ScanSessions)
    query = query.filter(and_(models.ScanSessions.id == id))
    scan_sessions_edited_record = query.first()

    if scan_sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "page_count": page_count,
            "document_id": document_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(scan_sessions_edited_record, key, value)

        db.commit()

        db.refresh(scan_sessions_edited_record)

        scan_sessions_edited_record = (
            scan_sessions_edited_record.to_dict()
            if hasattr(scan_sessions_edited_record, "to_dict")
            else vars(scan_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_sessions_edited_record": scan_sessions_edited_record},
    }
    return res


async def delete_scan_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScanSessions)
    query = query.filter(and_(models.ScanSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scan_sessions_deleted = record_to_delete.to_dict()
    else:
        scan_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_sessions_deleted": scan_sessions_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzd2FwbmlsLmEuZ2Fpa3dhZC4xOTg3QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjc0MjAwNjBkOTI3OTRkZmZiNjlkZGFlZjQ1ZTQ1ODUyIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogInN3YXBuaWxnYWlrd2FkIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxOTU4NDg0LCAiZXhwaXJ5X3RpbWUiOiAxNzgxOTU4NDg0ffVOmI3BPIxLfhRZXzURO0ZSOPnSs9chTxQ0UnhNnp_nJXColW_CNTo7mHU2C3b8lVIo-E7-c2rbPPTCVaLVHgs",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_030f87c912394137975e4c19a9dbce44",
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
            """SZo66WPWIbwdXrTDDi0VQ14ezoo_jaurk3uf_YzXI9w=""",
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
