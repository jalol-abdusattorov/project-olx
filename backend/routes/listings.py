from datetime import datetime as dt, timezone, timedelta
import json
import re
from typing import Annotated
import bson
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pymongo import ReturnDocument

from models import CreateListingRequest, BuyListingRequest, ListingRequest
from mongodb import *
from auth.services.auth_service import get_current_user_id
from routes.route_utils import apply_filters, get_applicable_attributes, get_applicable_filters, get_global_filter_definitions, query_builder, serialize_listings, swagger_bearer_scheme, validate_filters, validate_listing_attributes

from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import File, Form, UploadFile
from PIL import Image, UnidentifiedImageError


UPLOAD_DIR = Path("static/listings")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_IMAGES = 8
MAX_IMAGE_SIZE = 5 * 1024 * 1024

ALLOWED_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp"
}


async def save_listing_images(images: list[UploadFile]):
    if len(images) > MAX_IMAGES:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {MAX_IMAGES} images allowed."
        )

    saved_images = []

    for image in images:
        contents = await image.read(MAX_IMAGE_SIZE + 1)

        if len(contents) > MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"{image.filename} exceeds the 5 MB limit."
            )

        try:
            with Image.open(BytesIO(contents)) as img:
                image_format = img.format

                if image_format not in ALLOWED_FORMATS:
                    raise HTTPException(
                        status_code=400,
                        detail="Only JPEG, PNG and WEBP images are allowed."
                    )

                img.verify()

        except (UnidentifiedImageError, OSError):
            raise HTTPException(
                status_code=400,
                detail=f"{image.filename} is not a valid image."
            )

        extension = ALLOWED_FORMATS[image_format]
        filename = f"{uuid4().hex}{extension}"

        file_path = UPLOAD_DIR / filename
        file_path.write_bytes(contents)

        saved_images.append(f"/static/listings/{filename}")

    return saved_images



router = APIRouter()
invalid_id_exception = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")
permission_denied_exception = HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")


# AUTHORIZED
@router.post("/listings")
async def create_listing(
    listing_json: str = Form(...),
    attributes_json: str = Form(...),
    images: list[UploadFile] = File(default=[]),
    current_user: str = Depends(get_current_user_id)
):
    try:
        listing_data = json.loads(listing_json)
        attributes = json.loads(attributes_json)

        listing = ListingRequest(**listing_data)

        if not isinstance(attributes, dict):
            raise HTTPException(status_code=400, detail="Invalid attributes.")
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON data.")

    title = listing.title.strip()
    description = listing.description.strip()

    if not title: raise HTTPException(status_code=400, detail="Title can't be empty")
    if not description: raise HTTPException(status_code=400, detail="Description can't be empty")
    if not listing.subcategory_path: raise HTTPException(status_code=400, detail="Subcategory path can't be empty")

    current_subcategory = listing.subcategory_path[-1]

    # Validate attributes
    applicable_attributes = get_applicable_attributes(current_subcategory)
    validate_listing_attributes(attributes, applicable_attributes)

    image_urls = await save_listing_images(images)
    expiration = dt.now(timezone.utc) + timedelta(days=listing.expires_in)

    new_listing = {
        "seller_id": ObjectId(current_user),

        "title": title,
        "description": description,

        "category": listing.category_id,
        "subcategory_path": listing.subcategory_path,
        "current_subcategory": current_subcategory,

        "location": {
            "country": listing.location.country,
            "city": listing.location.city,
            "district": listing.location.district
        },

        "attributes": attributes,

        "images": image_urls,

        "payment": {
            "payment_method": listing.payment.payment_method,
            "price": listing.payment.price,
            "currency": listing.payment.currency,
        },

        "status": "active",
        "views_count": 0,

        "buyer_id": None,
        "buyer_info": None,
        "sold_at": None,

        "owner_type": listing.owner_type,

        "created_at": dt.now(timezone.utc),
        "expires_at": expiration
    }

    listing_id = listings_collection.insert_one(new_listing).inserted_id

    return {
        "ok": True,
        "_id": str(listing_id),
        "expiration": expiration,
        "images": image_urls
    }


# AUTHORIZED
@router.get("/listings")
def get_listings(
    subcategory_id: str,
    filters: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
    current_user: str = Depends(get_current_user_id)
):
    try:
        sub_id = ObjectId(subcategory_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    try:
        filters = json.loads(filters) if filters else {}
    except json.JSONDecodeError:
        raise HTTPException(400, "Invalid filters")

    filter_definitions = get_applicable_filters(sub_id)

    validate_filters(filters, filter_definitions)

    # Build MongoDB query
    query = query_builder(
        subcategory_id=sub_id,
        filters=filters,
        filter_definitions=filter_definitions
    )

    cursor = (
        listings_collection.find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    listings = list(cursor)
    total = listings_collection.count_documents(query)

    return {
        "ok": True,
        "total": total,
        "listings": serialize_listings(listings)
    }


# AUTHORIZED
@router.get("/listings/global_category/all")
def listings_from_global_category(
    global_category: str,
    filters: str = Query("{}"),
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
    current_user: str = Depends(get_current_user_id)
):
    try:
        gc_id = ObjectId(global_category)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    try:
        filters = json.loads(filters)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid filters JSON"
        )

    if not isinstance(filters, dict):
        raise HTTPException(
            status_code=400,
            detail="Filters must be a JSON object"
        )

    filter_definitions = get_global_filter_definitions()

    validate_filters(filters, filter_definitions)

    # Base query
    query = {
        "category": gc_id,
        "status": "active",
        "expires_at": {"$gt": dt.now(timezone.utc)}
    }

    apply_filters(query, filters, filter_definitions)

    cursor = (
        listings_collection.find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    listings = list(cursor)
    total = listings_collection.count_documents(query)

    return {
        "ok": True,
        "listings": serialize_listings(listings),
        "total": total,
    }


def path_builder(subcategory: dict) -> list:
    path = []
    current = subcategory

    while current:
        path.append({
            "_id": str(current['_id']),
            "name": current['name'],
            "level": current['level'],
        })

        if current['level'] == 1:
            global_category = categories_collection.find_one({ "_id": current['parent_id'] })
            if global_category:
                path.append({
                    "_id": str(global_category['_id']),
                    "name": global_category['name']
                })

                break

        current = subcategories_collection.find_one({ "_id": current['parent_id'] })

    path.reverse()
    return path

# AUTHORIZED
@router.get("/listings/{listing_id}")
def get_single_listing(
    listing_id: str,
    current_user: str = Depends(get_current_user_id),
):
    try:
        listing_id = ObjectId(listing_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    # 1. Listing

    listing = listings_collection.find_one({ "_id": listing_id })
    if not listing: raise HTTPException(status_code=404, detail="Listing not found")

    if str(listing['seller_id']) != current_user:
        listings_collection.update_one(
            { "_id": listing_id },
            { "$inc": { "views_count": 1 } }
        )

    listing['_id'] = str(listing['_id'])
    listing['seller_id'] = str(listing['seller_id'])
    listing['category'] = str(listing['category'])
    listing['current_subcategory'] = str(listing['current_subcategory'])
    listing['subcategory_path'] = [str(i) for i in listing['subcategory_path']]
    del listing['buyer_id']
    del listing['buyer_info']

    # 2. Seller info
    projectory = {
        "username": 1,
        "profile": 1,
        "location": 1,
        "created_at": 1
    }
    seller = users_collection.find_one({ "_id": ObjectId(listing['seller_id']) }, projectory)
    if not seller: raise HTTPException(status_code=404, detail="Seller not found")
    seller['_id'] = str(seller['_id'])

    # 3. Path
    subcategory = subcategories_collection.find_one({ "_id": ObjectId(listing['current_subcategory']) })
    if not subcategory: raise HTTPException(status_code=404, detail="Subcategory not found")
    path = path_builder(subcategory)

    return {
        "ok": True,
        "listing": listing,
        "seller": seller,
        "path": path,
    }


# AUTHORIZED
@router.get("/listings/search/search-by-title")
def search_listings_by_title(
    search: str,
    current_user: str = Depends(get_current_user_id)
):
    search = search.strip()
    if not search:
        raise HTTPException(status_code=403, detail="Search can't be empty")

    safe_target = re.escape(search)

    skip = 0
    limit = 50

    cursor = listings_collection.aggregate([
        {
            "$match": {
                "title": {
                    "$regex": safe_target,
                    "$options": "i"
                }
            }
        },
        {
            "$skip": skip
        },
        {
            "$limit": limit
        }
    ])

    listings = list(cursor)

    return {
        "ok": True,
        "total": len(listings),
        "listings": serialize_listings(listings),
    }


# AUTHORIZED & ADMIN
@router.put("/listings/reject-listing/{listing_id}")
def reject_listing(
    listing_id: str,

    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)]
):
    if not request.state.admin:
        raise permission_denied_exception

    try:
        listing_id = ObjectId(listing_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    listing = listings_collection.find_one({ "_id": listing_id })
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    if listing['status'] in ["expired", "sold", "rejected", "unavailable"]:
        return {
            "ok": False,
            "message": f"Cannot reject this listing. Status '{listing['status']}'"
        }

    updated = listings_collection.update_one({ "_id": listing_id }, { "$set": { "status": "rejected" } })
    return {
        "ok": True,
        "update": "Updated successfuly" if updated.modified_count == 1 else f"Updated {updated.modified_count}, something went wrong"
    }


# AUTHORIZED
@router.put("/listings/enable-listing/{listing_id}")
def enable_listing(
    listing_id: str,
    current_user: str = Depends(get_current_user_id)
):
    try:
        listing_id = ObjectId(listing_id)
        uid = ObjectId(current_user)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    listing = listings_collection.find_one_and_update(
        {
            "_id": listing_id,
            "seller_id": uid,
            "status": "inactive"
        },
        {
            "$set": {
                "status": "active"
            }
        }
    )
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    return {
        "ok": True,
        "listing_id": str(listing_id),
    }

# AUTHORIZED
@router.put("/listings/disable-listing/{listing_id}")
def disable_listing(
    listing_id: str,
    current_user: str = Depends(get_current_user_id)
):
    try:
        listing_id = ObjectId(listing_id)
        uid = ObjectId(current_user)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    listing = listings_collection.find_one_and_update(
        {
            "_id": listing_id,
            "seller_id": uid,
            "status": "active"
        },
        {
            "$set": {
                "status": "inactive"
            }
        }
    )
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    return {
        "ok": True,
        "listing_id": str(listing_id),
    }


# AUTHORIZED
@router.put("/listings/extend-listing/{listing_id}")
def extend_listing(
    listing_id: str,
    extending_days: int = Query(7, ge=7),
    current_user: str = Depends(get_current_user_id),
):
    try:
        listing_id = ObjectId(listing_id)
        uid = ObjectId(current_user)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    # Listing
    query = { "_id": listing_id, "seller_id": uid, "status": "expired" }

    listing = listings_collection.find_one(query)
    if not listing: raise HTTPException(status_code=404, detail="Listing not found")

    # Expiration
    now = dt.now(timezone.utc)
    current_expiration = listing["expires_at"]

    if current_expiration.tzinfo is None:
        current_expiration = current_expiration.replace(tzinfo=timezone.utc)

    base_date = max(now, current_expiration)
    extended_date = base_date + timedelta(days=extending_days)

    # Update
    listings_collection.update_one(query, { "$set": { "status": "active", "expires_at": extended_date } })

    return {
        "ok": True,
        "listing_id": str(listing_id),
        "extended_date": extended_date,
    }


# AUTHORIZED
@router.delete("/listings/{listing_id}")
def delete_listing(
    listing_id: str,
    request: Request,
    _: Annotated[str, Depends(swagger_bearer_scheme)],
):
    try:
        listing_id = ObjectId(listing_id)
        user_id = ObjectId(request.state.user['sub'])
    except bson.errors.InvalidId:
        raise invalid_id_exception

    listing = listings_collection.find_one({ "_id": listing_id })

    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    if listing.get("seller_id") != user_id:
        raise HTTPException(status_code=403, detail="Can't delete others listing")

    # Delete listing from MongoDB
    del_count = listings_collection.delete_one({ "_id": listing_id }).deleted_count

    if not del_count:
        raise HTTPException(status_code=500, detail="Failed to delete listing")

    # Delete associated images
    deleted_images = 0

    for image_url in listing.get("images", []):
        filename = Path(image_url).name
        image_path = UPLOAD_DIR / filename

        try:
            if image_path.is_file():
                image_path.unlink()
                deleted_images += 1

        except OSError as exc:
            print(f"Failed to delete image {image_path}: {exc}")

    return {
        "ok": True,
        "listing_id": str(listing_id),
        "deleted": "Success",
        "deleted_images": deleted_images
    }


# AUTHORIZED
@router.post("/listing/buy/{listing_id}")
def buy_listing(
    listing_id: str,
    data: BuyListingRequest,
    current_user: str = Depends(get_current_user_id),
):
    try:
        listing_id = ObjectId(listing_id)
        uid = ObjectId(current_user)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    now = dt.now(timezone.utc)

    result = listings_collection.update_one(
        {
            "_id": listing_id,
            "status": "active",
            "expires_at": { "$gt": now },
            "seller_id": { "$ne": uid }
        },
        {
            "$set": {
                "status": "sold",
                "buyer_id": uid,
                "buyer_info": data.model_dump(),
                "sold_at": now,
            }
        }
    )

    if result.modified_count == 0:
        listing = listings_collection.find_one(
            { "_id": listing_id },
            { "seller_id": 1, "status": 1, "expires_at": 1 }
        )

        if not listing:
            raise HTTPException(404, "Listing not found")

        if listing["seller_id"] == uid:
            raise HTTPException(403, "You cannot buy your own listing")

        raise HTTPException(409, "This listing is no longer available")

    return {
        "ok": True,
        "status": "sold",
        "listing_id": str(listing_id),
        "buyer_id": current_user
    }
