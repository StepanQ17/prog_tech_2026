import sqlite3

import pandas as pd

import info


class Letopisets():
    def __init__(self, db_path):
        self.con = sqlite3.connect(db_path)
        self.columns = self.sobrat_stolbtsy()
        self.zapisi = []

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

    def podgotov_bazu(self):
        cur = self.con.cursor()
        cur.execute("DROP TABLE IF EXISTS letopis;")
        cur.execute(f"CREATE TABLE letopis({', '.join(self.columns)});")
        self.con.commit()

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
        record = self.opishi(path)
        self.zapisi.append(record)
        return record

    def skolko(self):
        return len(self.zapisi)

    def oshibki(self):
        return [r for r in self.zapisi if r.get("error")]

    def tablitsa(self):
        return pd.DataFrame(self.zapisi, columns=self.columns)

    def zakroi(self):
        self.con.close()
