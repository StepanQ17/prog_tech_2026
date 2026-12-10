import codecs
import math
import os.path
import re
import zipfile
from xml.etree import ElementTree
from PIL import ExifTags, Image
from pymediainfo import MediaInfo
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pypdf import PdfReader
from charset_normalizer import from_bytes
from striprtf.striprtf import rtf_to_text
from bs4 import BeautifulSoup
from datetime import datetime


OFFICE_ATTR = [
    "title", "author", "last_modified_by", "subject", "keywords", "comment", "category",
    "revision", "created", "modified", "software",
]

APP_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}"


def get_docx(path):
    doc = Document(path)
    result = office_core(doc.core_properties)
    app = office_app(path)

    texts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                texts.append(cell.text)
    text = "\n".join(texts)

    result.update({
        "software": app.get("software"),
        "pages": to_int(app.get("Pages")),
        "paragraphs": len([p for p in doc.paragraphs if p.text.strip()]),
        "tables": len(doc.tables),
        "images": len(doc.inline_shapes),
        "word_count": len(text.split()),
        "char_count": sum(len(t) for t in texts),
    })
    return result

get_docx.attr = OFFICE_ATTR + ["pages", "paragraphs", "tables", "images", "word_count", "char_count"]
get_docx.kind = "document"


def get_xlsx(path):
    wb = load_workbook(path, read_only=True)
    try:
        props = wb.properties
        result = {
            "title": to_text(props.title),
            "author": to_text(props.creator),
            "last_modified_by": to_text(props.lastModifiedBy),
            "subject": to_text(props.subject),
            "keywords": to_text(props.keywords),
            "comment": to_text(props.description),
            "category": to_text(props.category),
            "revision": to_int(props.revision),
            "created": office_date(props.created),
            "modified": office_date(props.modified),
            "software": office_app(path).get("software"),
            "sheets": len(wb.sheetnames),
            "sheet_names": ", ".join(wb.sheetnames),
            "rows": sum(sheet_rows(ws) for ws in wb.worksheets),
            "cols": max((ws.max_column or 0 for ws in wb.worksheets), default=0),
        }
    finally:
        wb.close()
    return result

get_xlsx.attr = OFFICE_ATTR + ["sheets", "sheet_names", "rows", "cols"]
get_xlsx.kind = "document"


def get_pptx(path):
    prs = Presentation(path)
    result = office_core(prs.core_properties)

    texts = []
    images = 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                images += 1
            if shape.has_text_frame:
                texts.append(shape.text_frame.text)
    text = "\n".join(texts)

    result.update({
        "software": office_app(path).get("software"),
        "slides": len(prs.slides),
        "images": images,
        "word_count": len(text.split()),
        "char_count": sum(len(t) for t in texts),
    })
    return result

get_pptx.attr = OFFICE_ATTR + ["slides", "images", "word_count", "char_count"]
get_pptx.kind = "document"


def get_pdf(path):
    reader = PdfReader(path)
    result = dict.fromkeys(get_pdf.attr)
    result["pdf_version"] = reader.pdf_header.replace("%PDF-", "")
    result["encrypted"] = int(reader.is_encrypted)

    if reader.is_encrypted and not reader.decrypt(""):
        return result

    meta = reader.metadata or {}
    texts = [page.extract_text() or "" for page in reader.pages]
    text = "\n".join(texts)
    box = reader.pages[0].mediabox if reader.pages else None

    result.update({
        "title": to_text(meta.get("/Title")),
        "author": to_text(meta.get("/Author")),
        "subject": to_text(meta.get("/Subject")),
        "keywords": to_text(meta.get("/Keywords")),
        "software": to_text(meta.get("/Creator")),
        "producer": to_text(meta.get("/Producer")),
        "created": pdf_date(meta.get("/CreationDate")),
        "modified": pdf_date(meta.get("/ModDate")),
        "pages": len(reader.pages),
        "page_width_mm": round(float(box.width) * 25.4 / 72, 1) if box else None,
        "page_height_mm": round(float(box.height) * 25.4 / 72, 1) if box else None,
        "word_count": len(text.split()),
        "char_count": len(text.replace("\n", "")),
    })
    return result

get_pdf.attr = [
    "title", "author", "subject", "keywords", "software", "producer", "created", "modified",
    "pages", "pdf_version", "encrypted", "page_width_mm", "page_height_mm", "word_count", "char_count",
]
get_pdf.kind = "document"


def pdf_date(value):
    value = to_text(value)
    if value is None:
        return None
    value = value.replace("D:", "")
    try:
        return datetime.strptime(value[:14], "%Y%m%d%H%M%S").strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return value


def get_txt(path):
    with open(path, "rb") as f:
        raw = f.read()

    result = dict.fromkeys(get_txt.attr)
    result["has_bom"] = int(raw.startswith((codecs.BOM_UTF8, codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)))

    match = from_bytes(raw).best()
    if match is None:
        return result

    text = str(match).lstrip("\ufeff")
    lines = text.splitlines()
    result.update({
        "encoding": match.encoding,
        "line_endings": line_endings(text),
        "lines": len(lines),
        "word_count": len(text.split()),
        "char_count": sum(len(line) for line in lines),
    })
    return result

get_txt.attr = ["encoding", "has_bom", "line_endings", "lines", "word_count", "char_count"]
get_txt.kind = "document"


def line_endings(text):
    crlf = text.count("\r\n")
    counts = {
        "CRLF": crlf,
        "LF": text.count("\n") - crlf,
        "CR": text.count("\r") - crlf,
    }
    kinds = [name for name, count in counts.items() if count > 0]
    if not kinds:
        return None
    if len(kinds) > 1:
        return "mixed"
    return kinds[0]


def get_rtf(path):
    with open(path, "rb") as f:
        raw = f.read().decode("latin-1")

    encoding = rtf_encoding(raw)
    text = rtf_to_text(raw, encoding=encoding, errors="replace")
    lines = text.splitlines()

    start = raw.find("{\\info")
    info_block = raw[start:] if start >= 0 else ""
    generator = re.search(r"\{\\\*\\generator\s+([^;}]*)", raw)
    pages = re.search(r"\\nofpages(\d+)", info_block)

    return {
        "title": rtf_field(info_block, "title", encoding),
        "subject": rtf_field(info_block, "subject", encoding),
        "author": rtf_field(info_block, "author", encoding),
        "last_modified_by": rtf_field(info_block, "operator", encoding),
        "keywords": rtf_field(info_block, "keywords", encoding),
        "comment": rtf_field(info_block, "doccomm", encoding),
        "category": rtf_field(info_block, "category", encoding),
        "created": rtf_date(info_block, "creatim"),
        "modified": rtf_date(info_block, "revtim"),
        "software": to_text(generator.group(1)) if generator else None,
        "pages": int(pages.group(1)) if pages else None,
        "encoding": encoding,
        "word_count": len(text.split()),
        "char_count": sum(len(line) for line in lines),
    }

get_rtf.attr = [
    "title", "subject", "author", "last_modified_by", "keywords", "comment", "category",
    "created", "modified", "software", "pages", "encoding", "word_count", "char_count",
]
get_rtf.kind = "document"


def rtf_encoding(raw):
    match = re.search(r"\\ansicpg(\d+)", raw)
    if match:
        encoding = f"cp{match.group(1)}"
        try:
            codecs.lookup(encoding)
            return encoding
        except LookupError:
            pass
    return "cp1252"


def rtf_field(info_block, tag, encoding):
    match = re.search(r"\{\\" + tag + r"\s(.*?)\}", info_block, re.DOTALL)
    if not match:
        return None
    return to_text(rtf_to_text("{\\rtf1 " + match.group(1) + "}", encoding=encoding, errors="replace"))


def rtf_date(info_block, tag):
    match = re.search(r"\{\\" + tag + r"((?:\\[a-z]+\d+\s?)*)\}", info_block)
    if not match:
        return None
    parts = {key: int(value) for key, value in re.findall(r"\\(yr|mo|dy|hr|min|sec)(\d+)", match.group(1))}
    if "yr" not in parts:
        return None
    try:
        date = datetime(parts["yr"], parts.get("mo", 1), parts.get("dy", 1),
                        parts.get("hr", 0), parts.get("min", 0), parts.get("sec", 0))
    except ValueError:
        return None
    return date.strftime("%Y-%m-%d %H:%M:%S")


def get_html(path):
    with open(path, "rb") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    links = [a["href"].strip() for a in soup.find_all("a", href=True)]
    external = [link for link in links if link.lower().startswith(("http://", "https://", "//"))]
    result = {
        "title": to_text(soup.title.get_text()) if soup.title else None,
        "lang": to_text(soup.html.get("lang")) if soup.html else None,
        "encoding": soup.original_encoding,
        "comment": meta_content(soup, "name", "description"),
        "keywords": meta_content(soup, "name", "keywords"),
        "author": meta_content(soup, "name", "author"),
        "software": meta_content(soup, "name", "generator"),
        "og_title": meta_content(soup, "property", "og:title"),
        "og_type": meta_content(soup, "property", "og:type"),
        "links": len(links),
        "external_links": len(external),
        "images": len(soup.find_all("img")),
        "scripts": len(soup.find_all("script")),
        "headings": len(soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])),
    }

    for tag in soup(["script", "style", "noscript", "template"]):
        tag.decompose()
    words = (soup.body or soup).get_text(" ").split()
    result["word_count"] = len(words)
    result["char_count"] = len(" ".join(words))
    return result

get_html.attr = [
    "title", "lang", "encoding", "comment", "keywords", "author", "software", "og_title", "og_type",
    "links", "external_links", "images", "scripts", "headings", "word_count", "char_count",
]

get_html.kind = "document"

get_htm = get_html


def meta_content(soup, attr, value):
    tag = soup.find("meta", attrs={attr: re.compile(f"^{re.escape(value)}$", re.I)})
    if tag is None:
        return None
    return to_text(tag.get("content"))


def office_core(props):
    return {
        "title": to_text(props.title),
        "author": to_text(props.author),
        "last_modified_by": to_text(props.last_modified_by),
        "subject": to_text(props.subject),
        "keywords": to_text(props.keywords),
        "comment": to_text(props.comments),
        "category": to_text(props.category),
        "revision": props.revision or None,
        "created": office_date(props.created),
        "modified": office_date(props.modified),
    }


def office_app(path):
    try:
        with zipfile.ZipFile(path) as z:
            root = ElementTree.fromstring(z.read("docProps/app.xml"))
    except (KeyError, zipfile.BadZipFile, ElementTree.ParseError):
        return {}

    values = {child.tag.replace(APP_NS, ""): to_text(child.text) for child in root}
    software = values.get("Application")
    if software and values.get("AppVersion"):
        software = f"{software} {values['AppVersion']}"
    values["software"] = software
    return values


def office_date(value):
    if value is None:
        return None
    return value.strftime("%Y-%m-%d %H:%M:%S")


def sheet_rows(ws):
    if ws.max_row is not None:
        return ws.max_row
    return sum(1 for _ in ws.iter_rows(values_only=True))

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
            "iso": to_int(photo.get(ExifTags.Base.ISOSpeedRatings)),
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

image_info.kind = "image"

get_jpg = get_jpeg = get_png = get_gif = get_webp = image_info


def video_info(path):
    media = MediaInfo.parse(path)
    general = media.general_tracks[0]
    result = dict.fromkeys(video_info.attr)

    duration = to_number(general.duration)
    result.update({
        "format": general.format,
        "format_profile": general.format_profile,
        "duration": round(duration / 1000, 3) if duration else None,
        "bitrate": to_int(general.overall_bit_rate),
        "title": to_text(general.title) or to_text(general.movie),
        "author": to_text(general.performer),
        "comment": to_text(general.comment),
        "software": to_text(general.writing_application) or to_text(general.writing_library),
        "created": media_date(general.encoded_date or general.tagged_date or general.recorded_date),
        "video_tracks": len(media.video_tracks),
        "audio_tracks": len(media.audio_tracks),
        "subtitle_tracks": len(media.text_tracks),
    })

    if media.video_tracks:
        video = media.video_tracks[0]
        result.update({
            "width": to_int(video.width),
            "height": to_int(video.height),
            "fps": to_number(video.frame_rate),
            "frames": to_int(video.frame_count),
            "aspect_ratio": to_number(video.display_aspect_ratio),
            "rotation": to_number(video.rotation),
            "video_codec": video.format,
            "video_profile": video.format_profile,
            "video_bitrate": to_int(video.bit_rate),
            "bit_depth": to_int(video.bit_depth),
        })

    if media.audio_tracks:
        audio = media.audio_tracks[0]
        result.update({
            "audio_codec": audio.format,
            "audio_channels": to_int(audio.channel_s),
            "sample_rate": to_int(audio.sampling_rate),
            "audio_bitrate": to_int(audio.bit_rate),
        })

    return result

video_info.attr = [
    "width", "height", "format", "format_profile", "duration", "bitrate", "frames",
    "fps", "aspect_ratio", "rotation", "video_codec", "video_profile", "video_bitrate", "bit_depth",
    "audio_codec", "audio_channels", "sample_rate", "audio_bitrate",
    "video_tracks", "audio_tracks", "subtitle_tracks",
    "title", "author", "comment", "software", "created",
]

video_info.kind = "video"

get_mp4 = get_mkv = get_mov = get_avi = get_webm = video_info


def media_date(value):
    value = to_text(value)
    if value is None:
        return None
    value = value.replace("UTC", "").strip()
    try:
        date = datetime.strptime(value[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return value
    if date.year in (1904, 1970) and date.month == 1 and date.day == 1:
        return None
    return date.strftime("%Y-%m-%d %H:%M:%S")


def to_int(value):
    value = to_number(value)
    return int(value) if value is not None else None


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
