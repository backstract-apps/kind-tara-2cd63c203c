from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BoardElements(BaseModel):
    board_id: int
    type: str
    content_url: Optional[str]=None
    position_x: int
    position_y: int
    width: Optional[Union[int, float]]=None
    height: Optional[Union[int, float]]=None
    z_index: Optional[Union[int, float]]=None
    created_by: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBoardElements(BaseModel):
    board_id: int
    type: str
    content_url: Optional[str]=None
    position_x: int
    position_y: int
    width: Optional[Union[int, float]]=None
    height: Optional[Union[int, float]]=None
    z_index: Optional[Union[int, float]]=None
    created_by: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BoardMemberships(BaseModel):
    user_id: int
    board_id: int
    role: Optional[str]=None
    joined_at_dt: Optional[Any]=None


class ReadBoardMemberships(BaseModel):
    user_id: int
    board_id: int
    role: Optional[str]=None
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Boards(BaseModel):
    title: str
    cover_image_url: Optional[str]=None
    is_public: int
    workspace_id: int
    created_by: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBoards(BaseModel):
    title: str
    cover_image_url: Optional[str]=None
    is_public: int
    workspace_id: int
    created_by: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Comments(BaseModel):
    board_element_id: int
    author_id: int
    body: str
    created_at_dt: Optional[Any]=None


class ReadComments(BaseModel):
    board_element_id: int
    author_id: int
    body: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    type: str
    payload: Optional[str]=None
    read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    type: str
    payload: Optional[str]=None
    read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Palettes(BaseModel):
    board_id: int
    image_id: Optional[Union[int, float]]=None
    colors: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPalettes(BaseModel):
    board_id: int
    image_id: Optional[Union[int, float]]=None
    colors: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reactions(BaseModel):
    comment_id: int
    user_id: int
    emoji: str
    created_at_dt: Optional[Any]=None


class ReadReactions(BaseModel):
    comment_id: int
    user_id: int
    emoji: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    username: Optional[str]=None
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    username: Optional[str]=None
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Workspaces(BaseModel):
    name: str
    owner_user_id: int
    created_at_dt: Optional[Any]=None


class ReadWorkspaces(BaseModel):
    name: str
    owner_user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPalettes(BaseModel):
    board_id: int = Field(...)
    image_id: Optional[int]=None
    colors: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBoardElements(BaseModel):
    board_id: int = Field(...)
    type: str = Field(..., max_length=20)
    content_url: Optional[str]=None
    position_x: int = Field(...)
    position_y: int = Field(...)
    width: Optional[int]=None
    height: Optional[int]=None
    z_index: Optional[int]=None
    created_by: int = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    username: Optional[str]=None
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    username: Optional[str]=None
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkspaces(BaseModel):
    name: str = Field(..., max_length=255)
    owner_user_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkspacesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    owner_user_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReactions(BaseModel):
    comment_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    emoji: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    comment_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    emoji: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBoardMemberships(BaseModel):
    user_id: Union[int, float] = Field(...)
    board_id: Union[int, float] = Field(...)
    role: Optional[str]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBoardMembershipsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    board_id: Union[int, float] = Field(...)
    role: Optional[str]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBoards(BaseModel):
    title: str = Field(..., max_length=255)
    cover_image_url: Optional[str]=None
    is_public: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBoardsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    cover_image_url: Optional[str]=None
    is_public: Union[int, float] = Field(...)
    workspace_id: Union[int, float] = Field(...)
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBoardElementsId(BaseModel):
    id: str = Field(..., max_length=100)
    board_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=20)
    content_url: Optional[str]=None
    position_x: Union[int, float] = Field(...)
    position_y: Union[int, float] = Field(...)
    width: Optional[Union[int, float]]=None
    height: Optional[Union[int, float]]=None
    z_index: Optional[Union[int, float]]=None
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=50)
    payload: Optional[str]=None
    read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=50)
    payload: Optional[str]=None
    read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostComments(BaseModel):
    board_element_id: Union[int, float] = Field(...)
    author_id: Union[int, float] = Field(...)
    body: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    board_element_id: Union[int, float] = Field(...)
    author_id: Union[int, float] = Field(...)
    body: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPalettesId(BaseModel):
    id: str = Field(..., max_length=100)
    board_id: Union[int, float] = Field(...)
    image_id: Optional[Union[int, float]]=None
    colors: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetBoardsIdQueryParams(BaseModel):
    """Query parameter validation for get_boards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPalettesIdQueryParams(BaseModel):
    """Query parameter validation for get_palettes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBoardElementsIdQueryParams(BaseModel):
    """Query parameter validation for get_board_elements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_reactions_id"""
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


class GetWorkspacesIdQueryParams(BaseModel):
    """Query parameter validation for get_workspaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkspacesIdQueryParams(BaseModel):
    """Query parameter validation for delete_workspaces_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBoardMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for get_board_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBoardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_boards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBoardElementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_board_elements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePalettesIdQueryParams(BaseModel):
    """Query parameter validation for delete_palettes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBoardMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_board_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
