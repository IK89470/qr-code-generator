from flask import Flask, render_template, redirect, request, flash, url_for, send_from_directory
import os
import qr_code_sql

app = Flask(__name__)
app.secret_key = os.urandom(24)

qr_code_sql.init_db()

@app.route("/")
def index():
    con = qr_code_sql.get_db()
    rows = con.execute("SELECT id, filename, filepath FROM qrcodes").fetchall()
    con.close()
    return render_template("index.html", rows=rows)
@app.route("/create", methods=["POST"])
def create():
    link = request.form.get("link")
    filename = request.form.get("filename")
    success, message = qr_code_sql.create_qrcode(link, filename)
    if not success:
        flash(message, "error")
    else:
        flash("QR Code created successfully!", "success")
    return redirect("/")
@app.route("/delete/<int:qr_id>", methods=["POST"])
def delete(qr_id):
    qr_code_sql.delete_qrcode(qr_id)
    return redirect("/")
@app.route("/delete_all", methods=["POST"])
def delete_all():
    qr_code_sql.delete_all_qrcodes()
    return redirect("/")
@app.route('/view-qr/<filename>')
def view_qr(filename):
    return send_from_directory('qrcodes', filename)
if __name__ == "__main__":
    app.run(debug=True, port=5000)
