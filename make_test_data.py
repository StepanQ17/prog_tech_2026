from datetime import datetime
from io import BytesIO
from pathlib import Path

from docx import Document
from docx.shared import Cm
from fpdf import FPDF
from openpyxl import Workbook
from PIL import ExifTags, Image, ImageDraw
from PIL.PngImagePlugin import PngInfo
from PIL.TiffImagePlugin import IFDRational
from pptx import Presentation
from pptx.util import Inches
from pypdf import PdfWriter

DATA = Path(__file__).parent / "data"

AUTHOR = "Иван Тестов"
EDITOR = "Петр Проверкин"
CREATED = datetime(2025, 5, 1, 12, 0, 0)
MODIFIED = datetime(2025, 6, 15, 18, 30, 0)
PDF_PASSWORD = "skrepysh"

FONTS = [
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/Library/Fonts/Arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]

TEXT = (
    "Скрепыш обходит папку с файлами и собирает о каждом из них метаинформацию.\n"
    "Для фотографий это размер в пикселях, модель камеры и дата съемки, "
    "для видео длительность, разрешение и кодеки.\n"
    "У документов программа читает автора, заголовок, даты создания и изменения, "
    "а также число страниц, листов или слайдов.\n"
    "Все сведения Летописец записывает в базу данных, по одной строке на каждый файл."
)


def draw_picture(width, height, color):
    im = Image.new("RGB", (width, height), color)
    draw = ImageDraw.Draw(im)
    draw.rectangle((width // 10, height // 10, width // 2, height // 2), fill="white")
    draw.ellipse((width // 2, height // 2, width - 20, height - 20), fill="gold")
    return im


def make_exif(model):
    exif = Image.Exif()
    exif[ExifTags.Base.Make] = "TestCam"
    exif[ExifTags.Base.Model] = model
    exif[ExifTags.Base.Software] = "make_test_data.py"
    exif[ExifTags.Base.Artist] = "Ivan Testov"
    exif[ExifTags.Base.Orientation] = 1
    exif[ExifTags.Base.DateTime] = MODIFIED.strftime("%Y:%m:%d %H:%M:%S")

    photo = exif.get_ifd(ExifTags.IFD.Exif)
    photo[ExifTags.Base.DateTimeOriginal] = CREATED.strftime("%Y:%m:%d %H:%M:%S")
    photo[ExifTags.Base.ExposureTime] = IFDRational(1, 125)
    photo[ExifTags.Base.FNumber] = IFDRational(28, 10)
    photo[ExifTags.Base.ISOSpeedRatings] = 200
    photo[ExifTags.Base.FocalLength] = IFDRational(35, 1)

    gps = exif.get_ifd(ExifTags.IFD.GPSInfo)
    gps[ExifTags.GPS.GPSLatitudeRef] = "N"
    gps[ExifTags.GPS.GPSLatitude] = (IFDRational(55, 1), IFDRational(45, 1), IFDRational(21, 1))
    gps[ExifTags.GPS.GPSLongitudeRef] = "E"
    gps[ExifTags.GPS.GPSLongitude] = (IFDRational(37, 1), IFDRational(37, 1), IFDRational(4, 1))
    return exif


def make_frames(count, size):
    frames = []
    for i in range(count):
        im = Image.new("RGB", (size, size), "white")
        x = 20 + i * (size - 80) // (count - 1)
        ImageDraw.Draw(im).ellipse((x, size // 2 - 30, x + 60, size // 2 + 30), fill="orangered")
        frames.append(im)
    return frames


def make_images(folder):
    draw_picture(640, 480, "steelblue").save(
        folder / "photo.jpg",
        quality=90,
        dpi=(300, 300),
        exif=make_exif("TC-100"),
        comment="Тестовое фото".encode("utf-8"),
    )

    png_info = PngInfo()
    png_info.add_text("Title", "Тестовая картинка")
    png_info.add_text("Author", AUTHOR)
    png_info.add_text("Description", "PNG с текстовыми полями")
    draw_picture(800, 600, "seagreen").convert("RGBA").save(
        folder / "picture.png", pnginfo=png_info, dpi=(150, 150)
    )

    draw_picture(1024, 768, "indianred").save(
        folder / "picture.webp", quality=80, exif=make_exif("TC-200")
    )

    frames = make_frames(5, 200)
    frames[0].save(
        folder / "animation.gif",
        save_all=True,
        append_images=frames[1:],
        duration=200,
        loop=0,
        comment="Скрепыш".encode("utf-8"),
    )
    frames[0].save(
        folder / "animation.webp",
        save_all=True,
        append_images=frames[1:],
        duration=100,
        loop=3,
    )


def make_docx(path):
    doc = Document()
    doc.add_heading("Отчет о тестировании", level=1)
    for paragraph in TEXT.split("\n"):
        doc.add_paragraph(paragraph)

    table = doc.add_table(rows=3, cols=3)
    for i, row in enumerate(table.rows):
        for j, cell in enumerate(row.cells):
            cell.text = str(i * 3 + j + 1)

    doc.add_picture(str(DATA / "images" / "photo.jpg"), width=Cm(5))

    props = doc.core_properties
    props.author = AUTHOR
    props.last_modified_by = EDITOR
    props.title = "Тестовый документ Word"
    props.subject = "Скрепыш"
    props.keywords = "тест, метаданные"
    props.comments = "Создан скриптом make_test_data.py"
    props.revision = 3
    props.created = CREATED
    props.modified = MODIFIED
    doc.save(path)


def make_xlsx(path):
    wb = Workbook()
    sales = wb.active
    sales.title = "Продажи"
    sales.append(["Месяц", "Сумма"])
    for month, amount in [("Январь", 120), ("Февраль", 95), ("Март", 143)]:
        sales.append([month, amount])

    stock = wb.create_sheet("Склад")
    stock.append(["Товар", "Количество", "Цена"])
    for i in range(1, 21):
        stock.append([f"Товар {i}", i * 10, i * 2.5])

    props = wb.properties
    props.creator = AUTHOR
    props.lastModifiedBy = EDITOR
    props.title = "Тестовая книга Excel"
    props.subject = "Скрепыш"
    props.keywords = "тест, метаданные"
    props.created = CREATED
    props.modified = MODIFIED
    wb.save(path)


def make_pptx(path):
    prs = Presentation()
    slides = [
        ("Введение", "Что такое Скрепыш"),
        ("Результаты", "Какие метаданные удалось извлечь"),
        ("Выводы", "Что осталось сделать"),
    ]
    for title, text in slides:
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = title
        slide.placeholders[1].text = text

    slide.shapes.add_picture(str(DATA / "images" / "photo.jpg"), Inches(6), Inches(5), width=Inches(3))

    props = prs.core_properties
    props.author = AUTHOR
    props.last_modified_by = EDITOR
    props.title = "Тестовая презентация"
    props.subject = "Скрепыш"
    props.keywords = "тест, метаданные"
    props.revision = 2
    props.created = CREATED
    props.modified = MODIFIED
    prs.save(path)


def find_font():
    for font in FONTS:
        if Path(font).exists():
            return font
    raise FileNotFoundError("Не найден шрифт с кириллицей для PDF")


def pdf_with_text():
    pdf = FPDF(format="A4")
    pdf.add_font("Main", fname=find_font())
    pdf.set_font("Main", size=12)
    for i in range(1, 4):
        pdf.add_page()
        pdf.multi_cell(0, 8, f"Страница {i}\n{TEXT}")
    return BytesIO(bytes(pdf.output()))


def make_pdf(path, password=None):
    writer = PdfWriter(clone_from=pdf_with_text())
    writer.add_metadata({
        "/Title": "Тестовый PDF",
        "/Author": AUTHOR,
        "/Subject": "Скрепыш",
        "/Keywords": "тест, метаданные",
        "/Creator": "make_test_data.py",
        "/CreationDate": CREATED.strftime("D:%Y%m%d%H%M%S+03'00'"),
        "/ModDate": MODIFIED.strftime("D:%Y%m%d%H%M%S+03'00'"),
    })
    if password:
        writer.encrypt(user_password=password, owner_password="owner", algorithm="RC4-128")
    with open(path, "wb") as f:
        writer.write(f)


def make_txt(folder):
    (folder / "notes_utf8.txt").write_text(TEXT, encoding="utf-8")
    (folder / "notes_cp1251.txt").write_text(TEXT, encoding="cp1251")
    (folder / "notes_bom_lf.txt").write_text(TEXT, encoding="utf-8-sig", newline="\n")


def rtf_text(text):
    result = []
    for ch in text:
        if ch in "\\{}":
            result.append("\\" + ch)
        elif ord(ch) < 128:
            result.append(ch)
        else:
            result.append(f"\\u{ord(ch)}?")
    return "".join(result)


def rtf_text_cp1251(text):
    result = []
    for ch in text:
        if ord(ch) < 128:
            result.append(ch)
        else:
            result.append(f"\\'{ch.encode('cp1251')[0]:02x}")
    return "".join(result)


def rtf_date(tag, date):
    return f"{{\\{tag}\\yr{date.year}\\mo{date.month}\\dy{date.day}\\hr{date.hour}\\min{date.minute}}}"


def make_rtf(path):
    info = (
        "{\\info"
        f"{{\\title {rtf_text('Тестовый документ RTF')}}}"
        f"{{\\subject {rtf_text('Скрепыш')}}}"
        f"{{\\author {rtf_text(AUTHOR)}}}"
        f"{{\\operator {rtf_text(EDITOR)}}}"
        f"{{\\keywords {rtf_text('тест, метаданные')}}}"
        f"{{\\doccomm {rtf_text_cp1251('Комментарий в кодировке cp1251')}}}"
        + rtf_date("creatim", CREATED)
        + rtf_date("revtim", MODIFIED)
        + "{\\nofpages1}"
        + "}"
    )
    body = "\\par\n".join(rtf_text(line) for line in TEXT.split("\n"))
    content = (
        "{\\rtf1\\ansi\\ansicpg1251\\deff0\n"
        "{\\fonttbl{\\f0 Times New Roman;}}\n"
        "{\\*\\generator make_test_data.py;}\n"
        f"{info}\n"
        f"\\f0\\fs24 {body}\\par\n"
        "}\n"
    )
    path.write_text(content, encoding="ascii")


def make_html(path, encoding="utf-8"):
    if encoding == "utf-8":
        charset = '<meta charset="utf-8">'
    else:
        charset = f'<meta http-equiv="Content-Type" content="text/html; charset={encoding}">'

    paragraphs = "\n".join(f"<p>{line}</p>" for line in TEXT.split("\n"))
    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
{charset}
<title>Тестовая страница Скрепыша</title>
<meta name="description" content="Страница для проверки извлечения метаданных из HTML">
<meta name="keywords" content="тест, метаданные, html">
<meta name="author" content="{AUTHOR}">
<meta name="generator" content="make_test_data.py">
<meta property="og:title" content="Скрепыш">
<meta property="og:type" content="website">
<style>body {{ font-family: sans-serif; }}</style>
<script>console.log("этот текст не должен попасть в подсчет слов");</script>
</head>
<body>
<h1>Скрепыш</h1>
{paragraphs}
<h2>Ссылки</h2>
<ul>
<li><a href="https://www.python.org">Python</a></li>
<li><a href="https://pillow.readthedocs.io">Pillow</a></li>
<li><a href="https://pypdf.readthedocs.io">pypdf</a></li>
<li><a href="report.docx">Отчет</a></li>
</ul>
<h2>Картинки</h2>
<img src="../images/photo.jpg" alt="Фото">
<img src="../images/picture.png" alt="Картинка">
</body>
</html>
"""
    path.write_text(html, encoding=encoding)


def make_broken(folder):
    (folder / "broken.jpg").write_bytes(b"this is not a picture")
    (folder / "broken.docx").write_bytes(b"this is not a zip archive")
    (folder / "broken.pdf").write_bytes(b"%PDF-1.4\nthis pdf is cut off")
    (folder / "no_extension").write_bytes(b"file without extension")


def main():
    images = DATA / "images"
    docs = DATA / "docs"
    broken = DATA / "broken"
    for folder in (images, docs, broken):
        folder.mkdir(parents=True, exist_ok=True)

    make_images(images)
    make_docx(docs / "report.docx")
    make_xlsx(docs / "table.xlsx")
    make_pptx(docs / "slides.pptx")
    make_pdf(docs / "document.pdf")
    make_pdf(docs / "document_encrypted.pdf", password=PDF_PASSWORD)
    make_txt(docs)
    make_rtf(docs / "document.rtf")
    make_html(docs / "page.html")
    make_html(docs / "page_cp1251.htm", encoding="windows-1251")
    make_broken(broken)

    for folder in (images, docs, broken):
        for path in sorted(folder.iterdir()):
            print(f"{path.relative_to(DATA)}: {path.stat().st_size} байт")


if __name__ == "__main__":
    main()
