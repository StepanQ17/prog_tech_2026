import os
import sqlite3

import pandas as pd

import info


INTEGER = {
    "size", "width", "height", "frames", "bitrate", "video_bitrate", "bit_depth",
    "audio_channels", "sample_rate", "audio_bitrate", "video_tracks", "audio_tracks", "subtitle_tracks",
    "revision", "pages", "paragraphs", "tables", "images", "word_count", "char_count",
    "has_alpha", "dpi_x", "dpi_y", "is_animated", "loop", "orientation", "iso",
    "links", "external_links", "scripts", "headings", "encrypted", "slides",
    "has_bom", "lines", "sheets", "rows", "cols",
}

REAL = {
    "duration", "fps", "aspect_ratio", "rotation", "exposure_time", "f_number", "focal_length",
    "gps_latitude", "gps_longitude", "page_width_mm", "page_height_mm",
}


class Letopisets():
    def __init__(self, db_path):
        self.con = sqlite3.connect(db_path, isolation_level=None)
        self.columns = self.sobrat_stolbtsy()
        placeholders = ", ".join("?" for _ in self.columns)
        self.insert_sql = f"INSERT INTO letopis ({', '.join(self.columns)}) VALUES ({placeholders})"

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.zakroi()

    def sobrat_stolbtsy(self):
        columns = list(info.get_default.attr) + ["file_type"]
        for name in sorted(dir(info)):
            if not name.startswith("get_"):
                continue
            for attr in getattr(info, name).attr:
                if attr not in columns:
                    columns.append(attr)
        columns.append("error")
        return columns

    def tip(self, column):
        if column == "path":
            return "TEXT PRIMARY KEY"
        if column in INTEGER:
            return "INTEGER"
        if column in REAL:
            return "REAL"
        return "TEXT"

    def podgotov_bazu(self):
        columns = ", ".join(f"{c} {self.tip(c)}" for c in self.columns)
        self.con.execute("BEGIN")
        self.con.execute("DROP TABLE IF EXISTS letopis")
        self.con.execute(f"CREATE TABLE letopis ({columns})")

    def opishi(self, path):
        func = getattr(info, f"get_{info.file_ext(path)}", info.get_unknown)

        record = info.get_default(path)
        record["file_type"] = getattr(func, "kind", "other")
        try:
            record.update(func(path))
        except Exception as e:
            record["error"] = f"{type(e).__name__}: {e}"
        return record

    def zapishi(self, path):
        record = self.opishi(os.path.abspath(path))
        values = [to_sql(record.get(c)) for c in self.columns]
        self.con.execute(self.insert_sql, values)
        return record

    def sohrani(self):
        self.con.execute("COMMIT")

    def skolko(self):
        return self.con.execute("SELECT COUNT(*) FROM letopis").fetchone()[0]

    def oshibki(self):
        return self.con.execute("SELECT path, error FROM letopis WHERE error IS NOT NULL").fetchall()

    def tablitsa(self):
        return pd.read_sql_query("SELECT * FROM letopis", self.con)

    def zakroi(self):
        if self.con.in_transaction:
            self.con.execute("ROLLBACK")
        self.con.close()


def to_sql(value):
    if value is None or isinstance(value, (int, float, str)):
        return value
    return str(value)
