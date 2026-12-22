from datetime import datetime as dt, timedelta, timezone
from typing import Annotated, Literal
from bson import ObjectId
import bson
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pymongo.errors import DuplicateKeyError

from auth.models.token import Token
from models import UserEditRequest, UserRequest
from mongodb import *
from auth.utils.auth_utils import get_password_hash
from routes.route_utils import serialize_listings, swagger_bearer_scheme, validate_user_registration
from auth.services.auth_service import create_access_token, get_current_user_id


router = APIRouter()

invalid_id_exception = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")
permission_denied_exception = HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")


@router.post("/users")
def create_user(
    user: UserRequest
):
    user = validate_user_registration(user)

    new_user = {
        "username": user.username,
        "email": user.email,
        "password_hash": get_password_hash(user.password),

        "profile": {
            "fullname": user.fullname,
            "phone": user.phone,
            "about": user.about,
        },

        "location": {
            "country": user.location.country,
            "city": user.location.city,
            "district": user.location.district,
        },

        "role": "user",
        "created_at": dt.now(timezone.utc)
    }

    try:
        user_id = users_collection.insert_one(new_user).inserted_id
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Username or email is already taken"
        )

    access_token_expires = timedelta(minutes=1440)
    access_token = create_access_token(
        data={'sub': str(user_id), 'email': new_user['email']},
        expires_delta=access_token_expires
    )

    return {"user_id": str(user_id), 'token': Token(access_token=access_token, token_type='bearer')}


# AUTHORIZED
@router.get("/users/{user_id}")
def get_user(
    user_id: str,
    current_user: str = Depends(get_current_user_id),
):
    try:
        uid = ObjectId(user_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    user = users_collection.find_one({  "_id": uid })
    del user['password_hash']
    del user['email']
    del user['_id']

    return {
        "ok": True,
        "user": user,
    }


# AUTHORIZED
@router.put("/users")
def edit_profile(
    edit: UserEditRequest,
    current_user: str = Depends(get_current_user_id)
):
    try:
        uid = ObjectId(current_user)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    edit = edit.model_dump(exclude_none=True)

    if "profile" in edit:
        profile = edit.pop("profile")

        for key, value in profile.items():
            edit[f"profile.{key}"] = value

    
    updated = users_collection.update_one({ "_id": uid }, { "$set": edit })    
    if not updated.matched_count:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "ok": True,
        "message": "Edited successfuly" if updated.modified_count == 1 else f"Already like this. Nothing changed.",
    }


# AUTHORIZED & ADMIN
@router.delete("/users/{user_id}")
def delete_user_account(
    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)],

    user_id: str,
    delete_listings: bool,
):
    try:
        uid = ObjectId(user_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    if not request.state.admin:
        raise permission_denied_exception

    if delete_listings:
        deleted_count = listings_collection.delete_many({ "seller_id": uid }).deleted_count

        return {
            "ok": True,
            "deleted": f"Deleted {deleted_count} documents (listings)" if deleted_count else "Deleted 0 documents (listings). User never had listings"
        }

    update = listings_collection.update_many({ "seller_id": uid }, { "$set": { "status": "unavailable" } })
    return {
        "ok": True,
        "message": f"Updated {update.modified_count} documents (listings)" if update.modified_count >= 1 else f"Updated {update.modified_count} document (listing), something went wrong"
    }


# AUTHORIZED
@router.get("/users/account/listings")
def get_users_listings(
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
    status: Literal["active", "inactive", "expired", "rejected", "sold"] | None = None,
    current_user: str = Depends(get_current_user_id)
):
    try:
        oid = ObjectId(current_user)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    query = { "seller_id": oid }
    if status: query["status"] = status

    cursor = (
        listings_collection.find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    listings = list(cursor)

    # Statistics -- "active", "inactive", "expired", "rejected" and "sold"
    second_query = { "seller_id": oid }
    total = listings_collection.count_documents(second_query)

    second_query['status'] = "active"
    active_count = listings_collection.count_documents(second_query)

    second_query['status'] = "inactive"
    inactive_count = listings_collection.count_documents(second_query)

    second_query['status'] = "expired"
    expired_count = listings_collection.count_documents(second_query)

    second_query['status'] = "rejected"
    rejected_count = listings_collection.count_documents(second_query)

    second_query['status'] = "sold"
    sold_count = listings_collection.count_documents(second_query)

    return {
        "ok": True,
        "count": total,

        "active_count": active_count,
        "inactive_count": inactive_count,
        "expired_count": expired_count,
        "rejected_count": rejected_count,
        "sold_count": sold_count,

        "total": len(listings),
        "listings": serialize_listings(listings, keep_buyer=True),
    }

