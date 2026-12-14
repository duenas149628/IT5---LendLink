from io import BytesIO
from pathlib import Path
from uuid import uuid4

from flask import abort, current_app, send_from_directory
from PIL import Image, ImageOps


def photo_directory():
    return Path(current_app.instance_path) / "collateral"


def save_photo(upload):
    if not upload:
        return None

    limit = 5 * 1024 * 1024
    data = upload.stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Choose a collateral photo of 5 MB or less.")

    try:
        with Image.open(BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as image:
            if image.width * image.height > 25000000:
                raise ValueError("Choose a photo of 25 megapixels or less.")
            image.thumbnail((1600, 1600))
            photo = ImageOps.exif_transpose(image).convert("RGB")
            photo.info.clear()
    except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError("Choose a valid JPEG, PNG or WebP photo.") from exc

    directory = photo_directory()
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{uuid4().hex}.jpg"
    try:
        photo.save(path, quality=85)
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return path


def serve_photo(loan):
    """Call only after the loan detail route authorizes the viewer."""
    if not loan.collateral_photo:
        abort(404)
    response = send_from_directory(photo_directory(), loan.collateral_photo)
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response
