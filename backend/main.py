import os
from dotenv import load_dotenv, find_dotenv
from contextlib import asynccontextmanager
from datetime import datetime as dt, timezone
from fastapi.responses import JSONResponse
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import jwt
from pathlib import Path
from datetime import timedelta
import time

from mongodb import listings_collection
from routes.users import router as users_router
from auth.routes.auth_router import auth_router
from routes.categories import router as categories_router
from routes.subcategories import router as subcategories_router
from routes.listings import router as listings_router
from routes.attributes import router as attributes_router
from routes.filters import router as filters_router


dotenv_path = find_dotenv()
load_dotenv(dotenv_path)

UPLOAD_DIR = Path("static/listings")
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
public_endpoints = ["/docs", "/openapi.json", "/api/auth/login", "/users", "/"]


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Open the public endpoints because they dont need auth
        if request.url.path in public_endpoints or request.url.path.startswith("/static/"):
            return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(status_code=401, content={"detail": "Not Authorized"})

        try:
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

            # Inject user, token payload and admin status into state for auth 
            request.state.user = payload
            request.state.token_string = token
            request.state.admin = payload.get('admin', False)

        except jwt.ExpiredSignatureError:
            return JSONResponse(status_code=403, content={"detail": "Token has expired"})
        except jwt.PyJWTError:
            return JSONResponse(status_code=401, content={"detail": "Invalid token"})

        return await call_next(request)


def update_expired_listings():
    """Runs periodically in the background to bulk-update expired listings."""
    result = listings_collection.update_many(
        {
            "expires_at": { "$lt": dt.now(timezone.utc) },
            "status": { "$ne": "expired" }
        },
        {
            "$set": {
                "status": "expired"
            }
        }
    )

    if result.modified_count > 0:
        print(f"Background task: Expired {result.modified_count} listings.")

def cleanup_orphan_images():
    """Find and delete image files that aren't referenced by any listing."""

    referenced_images = set()
    listings = listings_collection.find({}, { "images": 1 })

    for listing in listings:
        for image_url in listing.get("images", []):
            referenced_images.add(Path(image_url).name)

    # Iterate through files in static/listings
    deleted_count = 0
    orphan_count = 0

    for image_path in UPLOAD_DIR.iterdir():
        if not image_path.is_file():
            continue
        if image_path.name in referenced_images:
            continue

        orphan_count += 1

        # Don't delete recently uploaded files.
        # This prevents deleting images before their listing is saved.
        file_age = time.time() - image_path.stat().st_mtime

        if file_age < 3600:  # 1 hour
            continue

        try:
            image_path.unlink()
            deleted_count += 1
            print(f"Deleted orphan image: {image_path.name}")

        except OSError as exc:
            print(f"Failed to delete {image_path.name}: {exc}")

    print(
        f"Image cleanup finished. "
        f"Orphans found: {orphan_count}, "
        f"Deleted: {deleted_count}"
    )

scheduler = BackgroundScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- STARTUP ---
    scheduler.add_job(update_expired_listings, "interval", minutes=3)
    scheduler.add_job(cleanup_orphan_images, "interval", hours=1)
    scheduler.start()
    print("Scheduler started.")
    
    yield

    # --- SHUTDOWN ---
    scheduler.shutdown()
    print("Scheduler shut down.")



app = FastAPI(title="Olx", lifespan=lifespan)
app.add_middleware(AuthMiddleware)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://2v50h9m1-5173.eun1.devtunnels.ms",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

app.include_router(users_router, tags=['Users'])
app.include_router(auth_router, prefix='/api')
app.include_router(categories_router, tags=["Categories"])
app.include_router(subcategories_router, tags=["Subcategories"])
app.include_router(listings_router, tags=["Listings"])
app.include_router(attributes_router, tags=["Attributes"])
app.include_router(filters_router, tags=["Filters"])


@app.get("/")
def get():
    return {"message": "homepage"}