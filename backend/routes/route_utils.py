from bson import ObjectId
from fastapi import HTTPException
from fastapi.security import HTTPBearer
from datetime import datetime as dt, timezone, date
import re
import phonenumbers

from mongodb import *


swagger_bearer_scheme = HTTPBearer(auto_error=False)



def validate_user_registration(user):
    # Username
    username = user.username.strip().lower()

    if not 3 <= len(username) <= 30:
        raise HTTPException(
            status_code=400,
            detail="Username must be between 3 and 30 characters"
        )

    if not re.fullmatch(r"[a-z0-9_.]+", username):
        raise HTTPException(
            status_code=400,
            detail="Username can only contain letters, numbers, dots and underscores"
        )

    if users_collection.find_one({"username": username}):
        raise HTTPException(
            status_code=409,
            detail="Username is already taken"
        )

    # Email
    email = user.email.strip().lower()

    if users_collection.find_one({"email": email}):
        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        )

    # Password
    if len(user.password) < 5:
        raise HTTPException(
            status_code=400,
            detail="Password must contain at least 5 characters"
        )

    if len(user.password) > 72:
        raise HTTPException(
            status_code=400,
            detail="Password cannot exceed 72 characters"
        )

    # Full name
    fullname = user.fullname.strip()

    if not 2 <= len(fullname) <= 100:
        raise HTTPException(
            status_code=400,
            detail="Full name must be between 2 and 100 characters"
        )

    # Phone
    try:
        parsed_phone = phonenumbers.parse(user.phone, None)

        if not phonenumbers.is_valid_number(parsed_phone):
            raise ValueError()

        phone = phonenumbers.format_number(
            parsed_phone,
            phonenumbers.PhoneNumberFormat.E164
        )

    except (phonenumbers.NumberParseException, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Invalid phone number"
        )

    # About
    about = user.about.strip() if user.about else None

    if about and len(about) > 500:
        raise HTTPException(
            status_code=400,
            detail="About cannot exceed 500 characters"
        )

    # Normalize values
    user.username = username
    user.email = email
    user.fullname = fullname
    user.phone = phone
    user.about = about

    return user

def serialize_listings(listings: list, keep_buyer: bool | None = None):
    for listing in listings:
        listing['_id'] = str(listing['_id'])
        listing['seller_id'] = str(listing['seller_id'])
        listing['category'] = str(listing['category'])
        listing['current_subcategory'] = str(listing['current_subcategory'])
        if not keep_buyer:
            del listing['buyer_id']
            del listing['buyer_info']

        if 'subcategory_path' in listing:
            listing['subcategory_path'] = [str(i) for i in listing['subcategory_path']]

    return listings


def get_applicable_attributes(subcategory_id: ObjectId) -> list[dict]:
    applicable = {}

    current = subcategories_collection.find_one({"_id": subcategory_id})

    if not current:
        raise HTTPException(status_code=404, detail="Subcategory not found")

    # Attributes belonging directly to the selected subcategory
    own_attributes = attributes_collection.find({
        "subcategory_id": subcategory_id,
        "is_active": True
    })

    for attr in own_attributes:
        applicable[attr["key"]] = attr

    # Walk through ancestors
    parent_id = current.get("parent_id")

    while parent_id:
        parent = subcategories_collection.find_one({"_id": parent_id})

        if not parent:
            break

        inherited_attributes = attributes_collection.find({
            "subcategory_id": parent["_id"],
            "inherit": True,
            "is_active": True
        })

        for attr in inherited_attributes:
            # A more specific attribute takes precedence
            applicable.setdefault(attr["key"], attr)

        parent_id = parent.get("parent_id")

    return list(applicable.values())

def validate_listing_attributes(
    submitted_attributes: dict,
    applicable_attributes: list[dict]
):
    definitions = {
        attr["key"]: attr
        for attr in applicable_attributes
    }

    # Reject unknown attributes
    for key in submitted_attributes:
        if key not in definitions:
            raise HTTPException(
                status_code=400,
                detail=f"Attribute '{key}' is not applicable to this subcategory"
            )

    # Validate every applicable attribute
    for key, definition in definitions.items():
        value = submitted_attributes.get(key)

        if value is None or value == "":
            if definition.get("required", False):
                raise HTTPException(
                    status_code=400,
                    detail=f"Attribute '{definition['label']}' is required"
                )

            continue

        attr_type = definition["type"]
        options = definition.get("options") or []

        if attr_type == "select":
            if not isinstance(value, str) or value not in options:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid value for '{key}'"
                )

        elif attr_type == "multi_select":
            if (
                not isinstance(value, list)
                or not all(isinstance(v, str) for v in value)
                or len(value) != len(set(value))
                or not all(v in options for v in value)
            ):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid values for '{key}'"
                )

        elif attr_type == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise HTTPException(
                    status_code=400,
                    detail=f"'{key}' must be a number"
                )

            if "min_value" in definition and value < definition["min_value"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"'{key}' is below the minimum value"
                )

            if "max_value" in definition and value > definition["max_value"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"'{key}' exceeds the maximum value"
                )

        elif attr_type == "boolean":
            if not isinstance(value, bool):
                raise HTTPException(
                    status_code=400,
                    detail=f"'{key}' must be a boolean"
                )

        elif attr_type == "text":
            if not isinstance(value, str):
                raise HTTPException(
                    status_code=400,
                    detail=f"'{key}' must be text"
                )

            max_length = definition.get("max_length")

            if max_length and len(value) > max_length:
                raise HTTPException(
                    status_code=400,
                    detail=f"'{key}' exceeds the maximum length"
                )

        elif attr_type == "date":
            if not isinstance(value, str):
                raise HTTPException(
                    status_code=400,
                    detail=f"'{key}' must be a date"
                )

            try:
                date.fromisoformat(value)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail=f"'{key}' must use YYYY-MM-DD format"
                )


def validate_filters(
    filters: dict,
    filter_definitions: list[dict]
):
    definitions = {
        definition["key"]: definition
        for definition in filter_definitions
    }

    for key, value in filters.items():

        definition = definitions.get(key)

        if not definition:
            raise HTTPException(
                400,
                f"Unknown or unavailable filter: {key}"
            )

        filter_type = definition["type"]

        if filter_type in ("range", "number"):
            if not isinstance(value, dict):
                raise HTTPException(400, f"Invalid value for {key}")

            min_value = value.get("min")
            max_value = value.get("max")

            for number in (min_value, max_value):
                if number is not None and (
                    isinstance(number, bool)
                    or not isinstance(number, (int, float))
                ):
                    raise HTTPException(400, f"Invalid value for {key}")

            if min_value is not None and max_value is not None:
                if min_value > max_value:
                    raise HTTPException(400, f"Invalid range for {key}")

            if min_value is not None and min_value < definition["min"]:
                raise HTTPException(400, f"Minimum value exceeded for {key}")

            if max_value is not None and max_value > definition["max"]:
                raise HTTPException(400, f"Maximum value exceeded for {key}")

def get_applicable_filters(subcategory_id: ObjectId):
    return list(filters_collection.find({
        "is_active": True,
        "$or": [
            {"scope": "global"},
            {
                "scope": "special",
                "subcategory_id": subcategory_id
            }
        ]
    }))

def get_descendants(subcategory_id: ObjectId):
    descendants = [subcategory_id]

    children = list(subcategories_collection.find(
        { "parent_id": subcategory_id },
        { "_id": 1 }
    ))

    for child in children:
        descendants.extend(get_descendants(child["_id"]))

    return descendants


def get_global_filter_definitions():
    return list(filters_collection.find({
        "scope": "global",
        "is_active": True
    }))

def apply_filters(query: dict, filters: dict, filter_definitions: list[dict]):
    definitions = {
        definition["key"]: definition
        for definition in filter_definitions
    }

    for key, value in filters.items():
        definition = definitions.get(key)

        if not definition:
            continue

        field = definition["field"]
        filter_type = definition["type"]

        if filter_type in ["range", "number"]:
            conditions = {}

            if value.get("min") is not None:
                conditions["$gte"] = value["min"]

            if value.get("max") is not None:
                conditions["$lte"] = value["max"]

            if conditions:
                query[field] = conditions

        elif filter_type in ["select", "boolean", "text"]:
            query[field] = value

        elif filter_type in ["multiselect", "multi_select"]:
            if value:
                query[field] = {"$in": value}

    return query

def query_builder(
    subcategory_id: ObjectId,
    filters: dict,
    filter_definitions: list[dict]
):
    subcategory = subcategories_collection.find_one({
        "_id": subcategory_id
    })

    if not subcategory:
        raise HTTPException(
            status_code=404,
            detail="Subcategory not found"
        )

    descendants = get_descendants(subcategory_id)

    query = {
        "current_subcategory": {"$in": descendants},
        "status": "active",
        "expires_at": {"$gt": dt.now(timezone.utc)}
    }

    apply_filters(query, filters, filter_definitions)

    return query


def validate_attribute_value(attribute, value):
    attr_type = attribute["type"]
    key = attribute["key"]

    if value is None:
        if attribute.get("required"):
            raise ValueError(f"{key} is required")
        return

    if attr_type == "select":
        if not isinstance(value, str):
            raise ValueError(f"{key} must be a string")

        if value not in attribute.get("options", []):
            raise ValueError(f"Invalid option for {key}")

    elif attr_type == "multi_select":
        if not isinstance(value, list):
            raise ValueError(f"{key} must be a list")

        if not all(isinstance(item, str) for item in value):
            raise ValueError(f"All values of {key} must be strings")

        if len(value) != len(set(value)):
            raise ValueError(f"Duplicate values are not allowed for {key}")

        invalid_options = set(value) - set(attribute.get("options", []))

        if invalid_options:
            raise ValueError(f"Invalid options for {key}: {invalid_options}")

    elif attr_type == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{key} must be a number")

        if attribute.get("min_value") is not None:
            if value < attribute["min_value"]:
                raise ValueError(f"{key} is below the minimum value")

        if attribute.get("max_value") is not None:
            if value > attribute["max_value"]:
                raise ValueError(f"{key} exceeds the maximum value")

    elif attr_type == "boolean":
        if not isinstance(value, bool):
            raise ValueError(f"{key} must be a boolean")

    elif attr_type == "text":
        if not isinstance(value, str):
            raise ValueError(f"{key} must be a string")

        if attribute.get("max_length") is not None:
            if len(value) > attribute["max_length"]:
                raise ValueError(f"{key} is too long")

    elif attr_type == "date":
        if not isinstance(value, str):
            raise ValueError(f"{key} must be a date string")

        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError(f"{key} must use YYYY-MM-DD format")

def validate_listing_attributes(attributes, applicable_attributes):
    definitions = {
        attr["key"]: attr
        for attr in applicable_attributes
        if attr.get("is_active", True)
    }

    # Reject unknown attributes
    unknown = set(attributes.keys()) - set(definitions.keys())

    if unknown:
        raise ValueError(f"Unknown attributes: {', '.join(unknown)}")

    # Check required attributes and validate submitted values
    for key, definition in definitions.items():
        value = attributes.get(key)

        if key not in attributes and definition.get("required"):
            raise ValueError(f"{key} is required")

        validate_attribute_value(definition, value)
