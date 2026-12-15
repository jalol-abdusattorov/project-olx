from datetime import datetime as dt, timezone, timedelta
from typing import Annotated
import bson
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from models import FilterRequest, SpecialFilterRequest
from mongodb import *
from auth.services.auth_service import get_current_user_id
from routes.route_utils import swagger_bearer_scheme


router = APIRouter()
invalid_id_exception = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")
permission_denied_exception = HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")


# AUTHORIZED & ADMIN
@router.post("/filters/global")
def create_global_filter(
    global_filter: FilterRequest,

    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)],
):
    if not request.state.admin:
        raise permission_denied_exception

    new_filter = global_filter.model_dump(exclude_none=True)
    new_filter['scope'] = 'global'

    filter_id = filters_collection.insert_one(new_filter).inserted_id

    return {
        "ok": True,
        "filter_id": str(filter_id)
    }


# AUTHORIZED & ADMIN
@router.post("/filters/special")
def create_special_filter(
    special_filter: SpecialFilterRequest,

    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)],
):
    if not request.state.admin:    
        raise permission_denied_exception

    try:
        subcategory_id = ObjectId(special_filter.subcategory_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    new_filter = special_filter.model_dump(exclude_none=True)
    new_filter["subcategory_id"] = subcategory_id
    new_filter["scope"] = "special"

    filter_id = filters_collection.insert_one(new_filter).inserted_id

    return {
        "ok": True,
        "filter_id": str(filter_id)
    }


# AUTHORIZED
@router.get("/filters")
def get_filters(
    active_only: bool = True,
    subcategory_id: str | None = None,
    current_user: str = Depends(get_current_user_id)
):
    if subcategory_id:
        try:
            subcategory_id = ObjectId(subcategory_id)
        except bson.errors.InvalidId:
            raise invalid_id_exception

    # Fetch global filters
    global_query = {"scope": "global"}

    if active_only:
        global_query["is_active"] = True

    global_filters = list(filters_collection.find(global_query))

    # Fetch applicable special filters
    special_filters = []

    if subcategory_id:
        current_subcategory = subcategories_collection.find_one(
            {"_id": subcategory_id}
        )

        if not current_subcategory:
            raise HTTPException(
                status_code=404,
                detail="Subcategory not found."
            )

        # Filters belonging to the selected subcategory always apply.
        selected_query = {
            "scope": "special",
            "subcategory_id": subcategory_id
        }

        if active_only:
            selected_query["is_active"] = True

        special_filters.extend(
            list(filters_collection.find(selected_query))
        )

        parent_id = current_subcategory.get("parent_id")

        while parent_id:
            parent_query = {
                "scope": "special",
                "subcategory_id": parent_id,
                "inherit": True
            }

            if active_only:
                parent_query["is_active"] = True

            special_filters.extend(
                list(filters_collection.find(parent_query))
            )

            parent = subcategories_collection.find_one(
                {"_id": parent_id},
                {"parent_id": 1}
            )

            if not parent:
                break

            parent_id = parent.get("parent_id")

    # Serialize ObjectIds
    for filter_doc in global_filters:
        filter_doc["_id"] = str(filter_doc["_id"])

    for filter_doc in special_filters:
        filter_doc["_id"] = str(filter_doc["_id"])
        filter_doc["subcategory_id"] = str(filter_doc["subcategory_id"])

    return {
        "ok": True,
        "global_filters": global_filters,
        "special_filters": special_filters
    }


# AUTHORIZED & ADMIN
@router.put("/filters/enable")
def enable_filter(
    filter_id: str,
    
    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)],
):
    try:
        filter_id = ObjectId(filter_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    if not request.state.admin:    
        raise permission_denied_exception

    update =filters_collection.update_one({ "_id": filter_id }, { "$set": { "is_active": True } })
    if update.matched_count == 0:
        raise HTTPException(status_code=404, detail="Filter not found")

    return {
        "ok": True,
        "message": "Enabling successfuly" if update.modified_count == 1 else "Already enabled, or something went wrong"
    }


# AUTHORIZED & ADMIN
@router.put("/filters/disable")
def disable_filter(
    filter_id: str,
    
    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)],
):
    if not request.state.admin:    
        raise permission_denied_exception

    try:
        filter_id = ObjectId(filter_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    update = filters_collection.update_one({ "_id": filter_id }, { "$set": { "is_active": False } })
    if update.matched_count == 0:
        raise HTTPException(status_code=404, detail="Filter not found")

    return {
        "ok": True,
        "message": "Disabled successfuly" if update.modified_count == 1 else "Already disabled, or something went wrong"
    }


# AUTHORIZED & ADMIN
@router.delete("/filters/{filter_id}")
def delete_filter(
    filter_id: str,

    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)],
):
    if not request.state.admin:    
        raise permission_denied_exception

    try:
        filter_id = ObjectId(filter_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    deleted_count = filters_collection.delete_one({ "_id": filter_id }).deleted_count
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="Filter not found")

    return {
        "ok": True,
        "message": "Deleted Successfuly" if deleted_count == 1 else f"Something went wrong, deleted {deleted_count} documents/filters"
    }
