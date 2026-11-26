from bson import ObjectId
from fastapi import HTTPException
from fastapi.security import HTTPBearer
from datetime import datetime as dt, timezone

from mongodb import attributes_collection, filters_collection


swagger_bearer_scheme = HTTPBearer(auto_error=False)

def serialize_listings(listings: list):
    for listing in listings:
        listing['_id'] = str(listing['_id'])
        listing['seller_id'] = str(listing['seller_id'])
        listing['category'] = str(listing['category'])
        listing['current_subcategory'] = str(listing['current_subcategory'])
        del listing['buyer_id']
        del listing['buyer_info']

        if 'subcategory_path' in listing:
            listing['subcategory_path'] = [str(i) for i in listing['subcategory_path']]

    return listings


def belongs_to_attribute(attribute_id: ObjectId, attributes: dict) -> bool: 
    attr = attributes_collection.find_one({ "_id": attribute_id })
    if not attr:
        raise HTTPException(status_code=404, detail="Attribute not found")

    if attr['attributes'].keys() != attributes.keys():
        return False

    for instance, attribute_value in zip(attr['attributes'].values(), attributes.values()):
        attr_instance = str(type(attribute_value))[8:-2]

        if attr_instance != instance:
            raise HTTPException(status_code=403, detail=f"Expected instance {instance}, got {attr_instance}")

    return True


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

def query_builder(
    subcategory_id: ObjectId,
    filters: dict,
    filter_definitions: list[dict]
):
    query = {
        "current_subcategory": subcategory_id,
        "status": "active",
        "expires_at": { "$gt": dt.now(timezone.utc) }
    }

    for filter_def in filter_definitions:
        key = filter_def['key']

        if key not in filters:
            continue

        value = filters[key]

        field = filter_def['field']
        filter_type = filter_def['type']

        if filter_type in ("range", "number"):
            condition = {}

            if value.get("min") is not None:
                condition["$gte"] = value["min"]

            if value.get("max") is not None:
                condition["$lte"] = value["max"]

            if condition:
                query[field] = condition

        elif filter_type == "select":
            query[field] = value

        elif filter_type == "multiselect":
            query[field] = {"$in": value}

        elif filter_type == "boolean":
            query[field] = value

    return query
