import math
import os.path
from PIL import ExifTags, Image
from datetime import datetime


def get_docx(path):
    return {}

get_docx.attr = []

def get_xlsx(path):
    return {}

get_xlsx.attr = []

def image_info(path):
    with Image.open(path) as im:
        exif = im.getexif()
        photo = exif.get_ifd(ExifTags.IFD.Exif)
        gps = exif.get_ifd(ExifTags.IFD.GPSInfo)
        png_text = im.text if im.format == "PNG" else {}
        dpi = im.info.get("dpi")
        animated = getattr(im, "is_animated", False)
        loop = im.info.get("loop")
        comment = im.info.get("comment")
        iso = to_number(photo.get(ExifTags.Base.ISOSpeedRatings))

        result = {
            "width": im.width,
            "height": im.height,
            "format": im.format,
            "color_mode": im.mode,
            "has_alpha": int("A" in im.mode or "transparency" in im.info),
            "dpi_x": round(dpi[0]) if dpi else None,
            "dpi_y": round(dpi[1]) if dpi else None,
            "is_animated": int(animated),
            "frames": getattr(im, "n_frames", 1),
            "duration": animation_duration(im) if animated else None,
            "loop": loop if animated else None,
            "camera_make": to_text(exif.get(ExifTags.Base.Make)),
            "camera_model": to_text(exif.get(ExifTags.Base.Model)),
            "software": to_text(exif.get(ExifTags.Base.Software)) or to_text(png_text.get("Software")),
            "orientation": exif.get(ExifTags.Base.Orientation),
            "date_taken": exif_date(photo.get(ExifTags.Base.DateTimeOriginal) or exif.get(ExifTags.Base.DateTime)),
            "exposure_time": to_number(photo.get(ExifTags.Base.ExposureTime)),
            "f_number": to_number(photo.get(ExifTags.Base.FNumber)),
            "iso": int(iso) if iso is not None else None,
            "focal_length": to_number(photo.get(ExifTags.Base.FocalLength)),
            "gps_latitude": gps_coord(gps.get(ExifTags.GPS.GPSLatitude), gps.get(ExifTags.GPS.GPSLatitudeRef)),
            "gps_longitude": gps_coord(gps.get(ExifTags.GPS.GPSLongitude), gps.get(ExifTags.GPS.GPSLongitudeRef)),
            "title": to_text(png_text.get("Title")),
            "author": to_text(png_text.get("Author")) or to_text(exif.get(ExifTags.Base.Artist)),
            "comment": to_text(comment) or to_text(png_text.get("Description")) or to_text(png_text.get("Comment")),
        }

    return result

image_info.attr = [
    "width", "height", "format", "color_mode", "has_alpha", "dpi_x", "dpi_y",
    "is_animated", "frames", "duration", "loop",
    "camera_make", "camera_model", "software", "orientation", "date_taken",
    "exposure_time", "f_number", "iso", "focal_length", "gps_latitude", "gps_longitude",
    "title", "author", "comment",
]

get_jpg = get_jpeg = get_png = get_gif = get_webp = image_info


def animation_duration(im):
    total = 0
    for i in range(im.n_frames):
        im.seek(i)
        im.load()
        total += im.info.get("duration", 0)
    im.seek(0)
    return total / 1000


def to_text(value):
    if value is None:
        return None
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    value = str(value).strip("\x00").strip()
    return value or None


def to_number(value):
    if isinstance(value, tuple):
        value = value[0] if value else None
    if value is None:
        return None
    try:
        value = float(value)
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    if math.isnan(value):
        return None
    return round(value, 6)


def exif_date(value):
    value = to_text(value)
    if value is None:
        return None
    try:
        return datetime.strptime(value, "%Y:%m:%d %H:%M:%S").strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return value


def gps_coord(values, ref):
    if not values or not ref:
        return None
    degrees, minutes, seconds = (float(v) for v in values)
    coord = degrees + minutes / 60 + seconds / 3600
    if ref in ("S", "W"):
        coord = -coord
    return round(coord, 6)


def get_inf(path):
    return {}

get_inf.attr = []

def get_unknown(path):
    return {}

get_unknown.attr = []

def get_default(path):
    return {
         'size': os.path.getsize(path),
         'path': path,
         'ext': file_ext(path),
         'mtime': datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d %H:%M:%S'),
         'ctime': datetime.fromtimestamp(os.path.getctime(path)).strftime('%Y-%m-%d %H:%M:%S'),
    }

get_default.attr = ["size", "path", "ext", "mtime", "ctime"]


def file_ext(path):
    return os.path.splitext(path)[1].lstrip(".").lower()
