import qrcode
import os
import sqlite3

DB_PATH = "qrcodes.db"

def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = get_db()
    con.execute("""CREATE TABLE IF NOT EXISTS qrcodes (
                    id INTEGER PRIMARY KEY,
                    filename TEXT,
                    filepath TEXT,
                    data TEXT
                    )""")
    con.commit()
    con.close()


def create_qrcode(qrlink, file_name, folder_path="qrcodes"):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
    filename = f"{file_name}.png"
    path = f"qrcodes/{filename}"
    full_path = os.path.join(folder_path, filename)

    if os.path.exists(full_path):
        return False, "File already exists!"

    qr_image = qrcode.make(qrlink) 
    qr_image.save(full_path)
    con = get_db()
    con.execute("INSERT INTO qrcodes (filename, filepath) VALUES (?, ?)", (filename, path,))
    con.commit()
    con.close()
    return True, "Success"

def delete_qrcode(qr_id):
    con = get_db()
    qr = con.execute("SELECT filename, filepath FROM qrcodes WHERE id = ?", (qr_id,)).fetchone()
    if qr:
        full_path = qr["filepath"]
        if not os.path.exists(full_path):
            full_path = os.path.join("qrcodes", qr["filename"])
        if os.path.exists(full_path):
            os.remove(full_path)
        con.execute("DELETE FROM qrcodes WHERE id = ?", (qr_id,))
        con.commit()
    con.close()
def delete_all_qrcodes():
    con = get_db()
    rows = con.execute("SELECT filepath FROM qrcodes").fetchall()
    for qr in rows:
        full_path = os.path.join("qrcodes", qr["filepath"])
        if not os.path.exists(full_path):
            full_path = qr["filepath"]
        if os.path.exists(full_path):
            os.remove(full_path)
    con.execute("DELETE FROM qrcodes")
    con.commit()
    con.close()