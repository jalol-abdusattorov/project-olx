from typing import Any, Literal
from bson import ObjectId
import bson
from pydantic import BaseModel, Field, EmailStr, model_validator
from pydantic_extra_types.country import CountryAlpha3
from mongodb import *
import geonamescache


class UserRequest(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(..., min_length=5, max_length=72)

    fullname: str
    phone: str
    about: str | None = None

    location: Location

    @model_validator(mode="after")
    def validate_inputs(self):
        self.username = self.username.strip()
        self.fullname = self.fullname.strip()
        self.phone = self.phone.strip()
        self.email = str(self.email).strip().lower()

        if self.about is not None:
            self.about = self.about.strip()

        return self

class SubcategoryRequest(BaseModel):
    parent_id: str
    name: str
    level: int


gc = geonamescache.GeonamesCache()
CITIES_DB = gc.get_cities()

class Location(BaseModel):
    country: CountryAlpha3
    city: str
    district: str


    @model_validator(mode="after")
    def validate_city_belongs_to_country(self) -> "Location":
        self.city = self.city.strip()
        self.district = self.district.strip()

        if not self.city or not self.district:
            raise ValueError("Values cannot be empty")
        
        city_lower = self.city.lower()
        country_code = self.country.alpha2.upper()

        # Check if any record matches both the city name and the country code
        match_found = any(
            c["name"].lower() == city_lower and c["countrycode"] == country_code
            for c in CITIES_DB.values()
        )

        if not match_found:
            raise ValueError(
                f"City '{self.city}' doesn't exist in {self.country}."
            )
        
        return self


class Payment(BaseModel):
    payment_method: Literal[
        "payme",
        "click",
        "uzum",
        "paynet",   
        "uzcard",
        "humo",
        "visa",
        "mastercard",
        "cash",
    ]
    price: float | int
    currency: Literal["UZS"]

    @model_validator(mode="after")
    def validate_currency_rules(self) -> "Payment":
        local_only_methods = {"payme", "click", "uzum", "paynet", "uzcard", "humo"}

        if self.currency == "USD" and self.payment_method in local_only_methods:
            raise ValueError(f"{self.payment_method.capitalize()} only supports UZS payments, not USD.")

        # if self.currency == "UZS" and self.price < 50:
        #     raise ValueError("Price is suspiciously low for UZS (under 50 so'm). Did you mean USD?")

        return self


class ListingRequest(BaseModel):
    title: str = Field(min_length=16, max_length=70)
    description: str = Field(min_length=16, max_length=1000)
    category_id: str

    # [ "6ab2...", "6ab45..." ]
    subcategory_path: list
    location: Location
    
    payment: Payment
    owner_type: Literal["private", "business"]

    expires_in: int = 30 # days

    @model_validator(mode="after")
    def validate_ids(self):
        """
        Validates ids, insures subcategory_path is correct, and in the right hierarchy order.
        hierarchy: 
        [level_1, level_2, level_3, ...] / Parent -> child / Ascending order
        """

        if len(self.subcategory_path) <= 0:
            raise ValueError(f"{self.subcategory_path} can't be empty")

        try:
            self.category_id = ObjectId(self.category_id)

            seen = set()
            unique_sub_path = []
            for subcategory_id in self.subcategory_path:
                sub_id = ObjectId(subcategory_id)

                if sub_id not in seen:
                    seen.add(sub_id)
                    unique_sub_path.append(sub_id)

            self.subcategory_path = unique_sub_path

        except bson.errors.InvalidId:
            raise ValueError(f"Invalid ID format")

        category = categories_collection.find_one({ "_id": self.category_id })
        if not category:
            raise ValueError(f"Category not found")

        subcategories = list(subcategories_collection.find(
            {
                "_id": { "$in": self.subcategory_path },
                "absolute_parent_id": self.category_id
            },
        ).sort({ "level": 1 }))

        if len(subcategories) != len(self.subcategory_path):
            raise ValueError(f"One or more subcategories doesn't exist or doesn't belong in the same category. {self.subcategory_path} {self.category_id}")

        sub_map = {sub['_id']: sub for sub in subcategories}
        for i, sub_id in enumerate(self.subcategory_path):
            current = sub_map[sub_id]

            if i == 0:
                if current.get('parent_id') != self.category_id:
                    raise ValueError("First subcategory must be direct child of main category")
            else:
                prev_id = self.subcategory_path[i - 1]
                if current.get('parent_id') !=  prev_id:
                    raise ValueError("Subcategories are in the wrong hierarchy order")

        return self

class CreateListingRequest(BaseModel):
    listing: ListingRequest
    attributes: dict


class AttributeRequest(BaseModel):
    category_id: str
    subcategory_id: str

    key: str = Field(min_length=1, max_length=100)
    label: str = Field(min_length=1, max_length=100)

    type: Literal[
        "select",
        "multi_select",
        "number",
        "boolean",
        "text",
        "date"
    ]

    options: list[str] | None = None

    min_value: float | None = None
    max_value: float | None = None
    max_length: int | None = Field(default=None, ge=1)

    required: bool = False
    inherit: bool = False
    is_active: bool = True

    @model_validator(mode="after")
    def validate_attribute(self):
        try:
            category_id = ObjectId(self.category_id)
            subcategory_id = ObjectId(self.subcategory_id)
        except bson.errors.InvalidId:
            raise ValueError("Invalid ID format")

        category = categories_collection.find_one({
            "_id": category_id
        })

        subcategory = subcategories_collection.find_one({
            "_id": subcategory_id
        })

        if not category:
            raise ValueError("Category not found")

        if not subcategory:
            raise ValueError("Subcategory not found")

        if subcategory.get("absolute_parent_id") != category_id:
            raise ValueError("Subcategory does not belong to this category")

        existing = attributes_collection.find_one({
            "subcategory_id": subcategory_id,
            "key": self.key
        })

        if existing:
            raise ValueError("Attribute with this key already exists")

        if self.type in ["select", "multi_select"]:
            if not self.options:
                raise ValueError("Options are required for select attributes")

            if len(self.options) != len(set(self.options)):
                raise ValueError("Duplicate options are not allowed")

        elif self.options:
            raise ValueError("Options are only allowed for select attributes")

        if self.min_value is not None and self.max_value is not None:
            if self.min_value > self.max_value:
                raise ValueError("min_value cannot exceed max_value")

        if self.type != "number" and (
            self.min_value is not None or self.max_value is not None
        ):
            raise ValueError("min_value and max_value are only allowed for number attributes")

        if self.max_length is not None and self.type != "text":
            raise ValueError("max_length is only allowed for text attributes")

        return self


class BaseFilterRequest(BaseModel):
    key: str = Field(min_length=1, max_length=100)
    field: str = Field(min_length=1, max_length=100)
    label: str = Field(min_length=1, max_length=100)

    type: Literal[
        "select",
        "multi_select",
        "range",
        "number",
        "boolean",
        "text"
    ]

    options: list[str] | None = None
    min: float | None = None
    max: float | None = None

    @model_validator(mode="after")
    def validate_filter(self):
        if self.type in ("select", "multi_select"):
            if not self.options:
                raise ValueError("Options are required for select filters")
        else:
            self.options = None

        if self.type == "range":
            if self.min is None or self.max is None:
                raise ValueError("Min and max are required for range filters")

        if self.type in ("range", "number"):
            if self.min is not None and self.max is not None:
                if self.min >= self.max:
                    raise ValueError("Min must be less than max")
        elif self.min is not None or self.max is not None:
            raise ValueError("Min and max are only allowed for numeric filters")

        return self

class FilterRequest(BaseFilterRequest):
    is_active: bool = True

class SpecialFilterRequest(BaseFilterRequest):
    subcategory_id: str
    unit: str | None = None
    is_active: bool
    inherit: bool = False


class Profile(BaseModel):
    fullname: str | None = None
    phone: str | None = None
    about: str | None = None


class UserEditRequest(BaseModel):
    username: str | None = None
    profile: Profile | None = None

    @model_validator(mode="after")
    def validate_inputs(self):
        if self.username:
            self.username = self.username.strip()

        if self.profile:
            self.profile.fullname = self.profile.fullname.strip() if self.profile.fullname else None
            self.profile.phone = self.profile.phone.strip() if self.profile.phone else None
            self.profile.about = self.profile.about.strip() if self.profile.about else None

        return self


class BuyListingRequest(BaseModel):
    fullname: str = Field(min_length=2, max_length=80)
    email: str = Field(min_length=4, max_length=50)
    phone: str = Field(min_length=7, max_length=20)
