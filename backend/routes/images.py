from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Response, UploadFile
from gridfs import NoFile

from auth import get_current_user
from db import db, r
from images import fs, save_image
from routes.auctions import find_auction

router = APIRouter(tags=["Images"])

# SVG is not allowed for uploads: an SVG file can contain JavaScript
ALLOWED_TYPES = ["image/png", "image/jpeg", "image/webp", "image/gif"]
MAX_SIZE = 2 * 1024 * 1024  # 2 MB


@router.get("/images/{image_id}")
def get_image(image_id: str):
    """Image bytes from GridFS. An image never changes, so the browser may keep it for a day
    (HTTP caching, so there is no need to also put images into Redis)."""
    if not ObjectId.is_valid(image_id):
        raise HTTPException(404, "Image not found")
    try:
        file = fs.get(ObjectId(image_id))
    except NoFile:
        raise HTTPException(404, "Image not found")
    return Response(file.read(), media_type=file.content_type,
                    headers={"Cache-Control": "public, max-age=86400"})


@router.post("/auctions/{auction_id}/images")
def upload_image(auction_id: str, file: UploadFile, user=Depends(get_current_user)):
    """The seller adds a photo. It goes first in the list, so it becomes the thumbnail;
    the generated picture stays after it."""
    auction = find_auction(auction_id)
    if auction["sellerId"] != str(user["_id"]):
        raise HTTPException(403, "Only the seller can add images")
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "Only PNG, JPEG, WebP or GIF images")
    data = file.file.read()
    if len(data) > MAX_SIZE:
        raise HTTPException(400, "Image must be smaller than 2 MB")

    image_id = save_image(data, file.content_type, auction_id)
    db.auctions.update_one({"_id": auction["_id"]}, {"$push": {"images": {"$each": [image_id], "$position": 0}}})
    r.delete(f"auction:{auction_id}")  # the cached auction has the old image list
    return {"imageId": image_id}
