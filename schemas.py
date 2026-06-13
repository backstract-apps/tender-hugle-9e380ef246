from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CloudSyncConfigs(BaseModel):
    user_id: int
    provider: str
    access_token: Optional[str]=None
    refresh_token: Optional[str]=None
    token_expires_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCloudSyncConfigs(BaseModel):
    user_id: int
    provider: str
    access_token: Optional[str]=None
    refresh_token: Optional[str]=None
    token_expires_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DocumentTags(BaseModel):
    document_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None


class ReadDocumentTags(BaseModel):
    document_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Documents(BaseModel):
    user_id: int
    folder_id: Optional[Union[int, float]]=None
    title: str
    page_count: Optional[Union[int, float]]=None
    status: Optional[str]=None
    thumbnail_url: Optional[str]=None
    tags: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDocuments(BaseModel):
    user_id: int
    folder_id: Optional[Union[int, float]]=None
    title: str
    page_count: Optional[Union[int, float]]=None
    status: Optional[str]=None
    thumbnail_url: Optional[str]=None
    tags: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Exports(BaseModel):
    document_id: int
    format: Optional[str]=None
    file_name: str
    file_size_bytes: Optional[Union[int, float]]=None
    quality_setting: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadExports(BaseModel):
    document_id: int
    format: Optional[str]=None
    file_name: str
    file_size_bytes: Optional[Union[int, float]]=None
    quality_setting: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Folders(BaseModel):
    user_id: int
    name: str
    color: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadFolders(BaseModel):
    user_id: int
    name: str
    color: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Pages(BaseModel):
    document_id: int
    page_number: Optional[Union[int, float]]=None
    original_image_url: Optional[str]=None
    enhanced_image_url: Optional[str]=None
    ocr_text: Optional[str]=None
    ocr_language: Optional[str]=None
    filter_applied: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPages(BaseModel):
    document_id: int
    page_number: Optional[Union[int, float]]=None
    original_image_url: Optional[str]=None
    enhanced_image_url: Optional[str]=None
    ocr_text: Optional[str]=None
    ocr_language: Optional[str]=None
    filter_applied: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ScanSessions(BaseModel):
    user_id: int
    document_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    page_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadScanSessions(BaseModel):
    user_id: int
    document_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    page_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    user_id: int
    default_export_format: Optional[str]=None
    ocr_language: Optional[str]=None
    dark_mode: Optional[Union[int, float]]=None
    cloud_sync_enabled: Optional[Union[int, float]]=None
    local_processing_only: Optional[Union[int, float]]=None
    subscription_tier: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUserPreferences(BaseModel):
    user_id: int
    default_export_format: Optional[str]=None
    ocr_language: Optional[str]=None
    dark_mode: Optional[Union[int, float]]=None
    cloud_sync_enabled: Optional[Union[int, float]]=None
    local_processing_only: Optional[Union[int, float]]=None
    subscription_tier: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPages(BaseModel):
    document_id: int = Field(...)
    page_number: Optional[int]=None
    original_image_url: Optional[str]=None
    enhanced_image_url: Optional[str]=None
    ocr_text: Optional[str]=None
    ocr_language: Optional[str]=None
    filter_applied: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPagesId(BaseModel):
    id: str = Field(..., max_length=100)
    document_id: Union[int, float] = Field(...)
    page_number: Optional[Union[int, float]]=None
    original_image_url: Optional[str]=None
    enhanced_image_url: Optional[str]=None
    ocr_text: Optional[str]=None
    ocr_language: Optional[str]=None
    filter_applied: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDocuments(BaseModel):
    user_id: Union[int, float] = Field(...)
    folder_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    page_count: Optional[Union[int, float]]=None
    status: Optional[str]=None
    thumbnail_url: Optional[str]=None
    tags: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    folder_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    page_count: Optional[Union[int, float]]=None
    status: Optional[str]=None
    thumbnail_url: Optional[str]=None
    tags: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCloudSyncConfigs(BaseModel):
    user_id: Union[int, float] = Field(...)
    provider: str = Field(..., max_length=30)
    access_token: Optional[str]=None
    refresh_token: Optional[str]=None
    token_expires_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCloudSyncConfigsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    provider: str = Field(..., max_length=30)
    access_token: Optional[str]=None
    refresh_token: Optional[str]=None
    token_expires_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFolders(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    color: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFoldersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    color: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    default_export_format: Optional[str]=None
    ocr_language: Optional[str]=None
    dark_mode: Optional[Union[int, float]]=None
    cloud_sync_enabled: Optional[Union[int, float]]=None
    local_processing_only: Optional[Union[int, float]]=None
    subscription_tier: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDocumentTags(BaseModel):
    document_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDocumentTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    document_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExports(BaseModel):
    document_id: Union[int, float] = Field(...)
    format: Optional[str]=None
    file_name: str = Field(..., max_length=255)
    file_size_bytes: Optional[Union[int, float]]=None
    quality_setting: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExportsId(BaseModel):
    id: str = Field(..., max_length=100)
    document_id: Union[int, float] = Field(...)
    format: Optional[str]=None
    file_name: str = Field(..., max_length=255)
    file_size_bytes: Optional[Union[int, float]]=None
    quality_setting: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    default_export_format: Optional[str]=None
    ocr_language: Optional[str]=None
    dark_mode: Optional[Union[int, float]]=None
    cloud_sync_enabled: Optional[Union[int, float]]=None
    local_processing_only: Optional[Union[int, float]]=None
    subscription_tier: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostScanSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    document_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    page_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutScanSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    document_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    page_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPagesIdQueryParams(BaseModel):
    """Query parameter validation for get_pages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFoldersIdQueryParams(BaseModel):
    """Query parameter validation for get_folders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_pages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCloudSyncConfigsIdQueryParams(BaseModel):
    """Query parameter validation for get_cloud_sync_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCloudSyncConfigsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cloud_sync_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFoldersIdQueryParams(BaseModel):
    """Query parameter validation for delete_folders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetScanSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_scan_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDocumentTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_document_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDocumentTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_document_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExportsIdQueryParams(BaseModel):
    """Query parameter validation for get_exports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_exports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScanSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_scan_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
