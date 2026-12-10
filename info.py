import os.path 
from PIL import Image
from datetime import datetime


def get_docx(path):
    return {}

get_docx.attr = []

def get_xlsx(path):
    return {}

get_xlsx.attr = []

def get_png(path):
    with Image.open(path) as im:
        width, height = im.size

    return {
        "width": width,
        "height": height,
    }

get_png.attr = ["width", "height"]

def get_jpg(path):
    with Image.open(path) as im:
        width, height = im.size

    return {
        "width": width,
        "height": height,
    }

get_jpg.attr = ["width", "height"]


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
