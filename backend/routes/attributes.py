from datetime import datetime as dt, timezone, timedelta
from typing import Annotated
import bson
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Request, status

from models import AttributeRequest
from mongodb import *
from auth.services.auth_service import get_current_user_id
from routes.route_utils import swagger_bearer_scheme


router = APIRouter()
invalid_id_exception = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")
permission_denied_exception = HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")


# AUTHORIZED & ADMIN
@router.post("/attributes")
def create_attribute(
    attribute: AttributeRequest,
    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)]
):
    if not request.state.admin:
        raise permission_denied_exception

    new_attribute = attribute.model_dump(exclude_none=True)
    new_attribute['category_id'] = ObjectId(new_attribute['category_id'])
    new_attribute['subcategory_id'] = ObjectId(new_attribute['subcategory_id'])

    attr_id = attributes_collection.insert_one(new_attribute).inserted_id

    return {
        "ok": True,
        "attr_id": str(attr_id)
    }


# AUTHORIZED
@router.get("/attributes")
def get_subcategory_attributes(
    subcategory_id: str | None = None,
    attribute_id: str | None = None,
    active_only: bool = True,
    current_user: str = Depends(get_current_user_id)
):
    if not subcategory_id and not attribute_id:
        raise HTTPException(
            status_code=400,
            detail="subcategory_id or attribute_id is required"
        )

    if attribute_id:
        try:
            attribute_id = ObjectId(attribute_id)
        except bson.errors.InvalidId:
            raise invalid_id_exception

        query = {"_id": attribute_id}
        if active_only:
            query["is_active"] = True

        attr = attributes_collection.find_one(query)
        if not attr:
            raise HTTPException(
                status_code=404,
                detail="Attribute not found"
            )

        attr["_id"] = str(attr["_id"])
        attr["category_id"] = str(attr["category_id"])
        attr["subcategory_id"] = str(attr["subcategory_id"])

        return {
            "ok": True,
            "attribute": attr
        }

    # Fetch applicable attributes for a subcategory
    try:
        subcategory_id = ObjectId(subcategory_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    subcategory = subcategories_collection.find_one({
        "_id": subcategory_id
    })

    if not subcategory:
        raise HTTPException(
            status_code=404,
            detail="Subcategory not found"
        )

    attributes = []

    # 1. Fetch attributes belonging to the selected subcategory
    selected_query = {
        "subcategory_id": subcategory_id
    }

    if active_only:
        selected_query["is_active"] = True

    attributes.extend(
        list(attributes_collection.find(selected_query))
    )

    # 2. Walk through parent subcategories
    parent_id = subcategory.get("parent_id")
    visited = {subcategory_id}

    while parent_id:
        if parent_id in visited:
            break

        visited.add(parent_id)

        # Fetch only inherited attributes from this parent
        parent_query = {
            "subcategory_id": parent_id,
            "inherit": True
        }

        if active_only:
            parent_query["is_active"] = True

        attributes.extend(
            list(attributes_collection.find(parent_query))
        )

        parent = subcategories_collection.find_one(
            {"_id": parent_id},
            {"parent_id": 1}
        )

        if not parent:
            break

        parent_id = parent.get("parent_id")

    # 3. Serialize ObjectIds
    for attr in attributes:
        attr["_id"] = str(attr["_id"])
        attr["category_id"] = str(attr["category_id"])
        attr["subcategory_id"] = str(attr["subcategory_id"])

    return {
        "ok": True,
        "attributes": attributes
    }


# AUTHORIZED & ADMIN
@router.delete("/attributes")
def delete_attribute(
    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)],

    subcategory_id: str,
):
    if not request.state.admin:
        raise permission_denied_exception

    try:
        subcategory_id = ObjectId(subcategory_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    del_count = attributes_collection.delete_one({ "subcategory_id": subcategory_id }).deleted_count

    return {
        "ok": True,
        "message": "Deleted successfuly" if del_count == 1 else "Something went wrong"
    }
