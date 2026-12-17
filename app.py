import os
import sqlite3

from flask import Flask, render_template, request

import settings


app = Flask(__name__)


def connect():
    con = sqlite3.connect(settings.DBPATH)
    con.row_factory = sqlite3.Row
    return con


def get_fields(con):
    return [row["name"] for row in con.execute("PRAGMA table_info(letopis)")]


def search(con, fields, field, value):
    if field not in fields:
        return [], []
    rows = con.execute(f'SELECT * FROM letopis WHERE "{field}" = ?', (value,)).fetchall()
    shown = [f for f in fields if any(row[f] is not None for row in rows)]
    return rows, shown


@app.route("/")
def index():
    con = connect()
    fields = get_fields(con)

    total = con.execute("SELECT COUNT(*) FROM letopis").fetchone()[0]

    top = con.execute("SELECT path, size FROM letopis ORDER BY size DESC LIMIT 10").fetchall()
    top = [(os.path.basename(row["path"]), row["path"], row["size"]) for row in top]

    exts = con.execute(
        "SELECT ext, COUNT(*) AS n FROM letopis GROUP BY ext ORDER BY n DESC, ext"
    ).fetchall()

    field = request.args.get("field")
    value = request.args.get("value", "").strip()
    rows, shown = [], []
    if field is not None:
        rows, shown = search(con, fields, field, value)

    con.close()
    return render_template(
        "index.html",
        total=total,
        top=top,
        exts=exts,
        fields=fields,
        field=field,
        value=value,
        rows=rows,
        shown=shown,
    )


if __name__ == "__main__":
    app.run(port=8080)
