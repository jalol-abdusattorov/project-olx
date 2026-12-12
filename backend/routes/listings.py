from datetime import datetime as dt, timezone, timedelta
import json
from typing import Annotated
import bson
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pymongo import ReturnDocument

from models import ListingRequest, BuyListingRequest
from mongodb import *
from auth.services.auth_service import get_current_user_id
from routes.route_utils import apply_filters, belongs_to_attribute, get_applicable_filters, get_global_filter_definitions, query_builder, serialize_listings, swagger_bearer_scheme, validate_filters


router = APIRouter()
invalid_id_exception = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")
permission_denied_exception = HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")


# AUTHORIZED
@router.post("/listings")
def create_listing(
    listing: ListingRequest,
    attribute_id: str,
    attributes: dict,
    current_user: str = Depends(get_current_user_id),
):
    try:attribute_id = ObjectId(attribute_id)
    except bson.errors.InvalidId: raise invalid_id_exception

    title = listing.title.strip()
    if not title: raise HTTPException(status_code=400, detail="Title can't be empty")

    description = listing.description.strip()
    if not description: raise HTTPException(status_code=400, detail="Description can't be empty")

    if not belongs_to_attribute(attribute_id, attributes):
        raise HTTPException(status_code=403, detail="Attribute doesn't match")

    current_subcategory = listing.subcategory_path[-1]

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
        "payment": {
            "payment_method": listing.payment.payment_method,
            "price": listing.payment.price,
            "currency": listing.payment.currency,
        },

        "status": "active", # --  "sold" / "expired" / "unavailable" / "rejected"
        "views_count": 0,

        "buyer_id": None,
        "buyer_info": None,
        "sold_at": None,

        "owner_type": listing.owner_type, # --  "Private" / "Business",
        "created_at": dt.now(timezone.utc),
        "expires_at": expiration
    }

    listing_id = listings_collection.insert_one(new_listing).inserted_id

    return {
        "ok": True,
        "_id": str(listing_id),
        "expiration": expiration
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


# AUTHORIZED
@router.get("/listing/{listing_id}")
def get_single_listing(
    listing_id: str,
    current_user: str = Depends(get_current_user_id),
):
    try:
        listing_id = ObjectId(listing_id)
    except bson.errors.InvalidId:
        raise invalid_id_exception

    listing = listings_collection.find_one_and_update(
        { "_id": listing_id },
        { "$inc": { "views_count": 1 } },
        return_document=ReturnDocument.AFTER
    )

    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    listing['_id'] = str(listing['_id'])
    listing['seller_id'] = str(listing['seller_id'])
    listing['category'] = str(listing['category'])
    listing['current_subcategory'] = str(listing['current_subcategory'])
    listing['subcategory_path'] = [str(i) for i in listing['subcategory_path']]
    del listing['buyer_id']
    del listing['buyer_info']

    return {
        "ok": True,
        "listing_id": str(listing_id),
        "listing": listing,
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

    del_count = listings_collection.delete_one({ "_id": listing_id }).deleted_count

    return {
        "ok": True,
        "listing_id": str(listing_id),
        "deleted": "Success" if del_count else "Failed",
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
