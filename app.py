# ================================================
# APLIKASI CRUD DATA KARYAWAN
# Dibuat dengan: Python Flask + MySQL
# Skema: Junior Web Programmer (JWP) - UJK
# ================================================

# Import library yang dibutuhkan
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

# Inisialisasi aplikasi Flask
app = Flask(__name__)
app.secret_key = "rahasia123"  # Kunci rahasia untuk session & flash message


# ================================================
# FUNGSI KONEKSI DATABASE
# ================================================
def koneksi():
    """
    Fungsi untuk membuat koneksi ke database MySQL.
    
    Return:
        conn: objek koneksi database jika berhasil
        None: jika koneksi gagal
    """
    try:
        conn = mysql.connector.connect(
            host="localhost",           # alamat server database
            user="root",                # username MySQL
            password="",               # password MySQL (kosong jika tidak ada)
            database="db_karyawan"     # nama database yang digunakan
        )
        return conn
    except Error as e:
        print(f"Error koneksi database: {e}")
        return None


# ================================================
# SETUP DATABASE - Membuat database & tabel
# ================================================
def setup_database():
    """
    Fungsi untuk membuat database dan tabel secara otomatis
    jika belum ada. Dijalankan sekali saat aplikasi pertama start.
    """
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )
        cursor = conn.cursor()

        cursor.execute("CREATE DATABASE IF NOT EXISTS db_karyawan")
        cursor.execute("USE db_karyawan")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS karyawan (
                id      INT AUTO_INCREMENT PRIMARY KEY,
                nama    VARCHAR(100) NOT NULL,
                jabatan VARCHAR(100) NOT NULL,
                gaji    DECIMAL(10,2) NOT NULL,
                no_telp VARCHAR(15) NOT NULL
            )
        """)

        conn.commit()
        conn.close()
        print("Database dan tabel berhasil disiapkan!")

    except Error as e:
        print(f"Error setup database: {e}")


# ================================================
# READ - Menampilkan semua data karyawan
# ================================================
@app.route("/")
def index():
    """
    Route halaman utama.
    Menampilkan semua data karyawan dari database.
    """
    try:
        conn = koneksi()
        if conn is None:
            flash("Gagal terhubung ke database!", "danger")
            return render_template("index.html", karyawan=[])

        cursor = conn.cursor()
        cursor.execute("SELECT * FROM karyawan")
        data = cursor.fetchall()
        conn.close()
        return render_template("index.html", karyawan=data)

    except Error as e:
        flash(f"Error mengambil data: {e}", "danger")
        return render_template("index.html", karyawan=[])


# ================================================
# CREATE - Menambah data karyawan baru
# ================================================
@app.route("/tambah", methods=["GET", "POST"])
def tambah():
    """
    Route untuk menambah karyawan baru.
    GET : Menampilkan form tambah karyawan
    POST: Menyimpan data karyawan baru ke database
    """
    if request.method == "POST":
        try:
            nama    = request.form["nama"]
            jabatan = request.form["jabatan"]
            gaji    = request.form["gaji"]
            no_telp = request.form["no_telp"]

            if not nama or not jabatan or not gaji or not no_telp:
                flash("Semua field harus diisi!", "danger")
                return render_template("tambah.html")

            conn = koneksi()
            if conn is None:
                flash("Gagal terhubung ke database!", "danger")
                return render_template("tambah.html")

            cursor = conn.cursor()
            sql = "INSERT INTO karyawan (nama, jabatan, gaji, no_telp) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (nama, jabatan, gaji, no_telp))
            conn.commit()
            conn.close()

            flash("Karyawan berhasil ditambahkan!", "success")
            return redirect(url_for("index"))

        except Error as e:
            flash(f"Error menambah data: {e}", "danger")
            return render_template("tambah.html")

    return render_template("tambah.html")


# ================================================
# UPDATE - Mengubah data karyawan
# ================================================
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    """
    Route untuk mengubah data karyawan berdasarkan ID.
    GET : Menampilkan form edit dengan data yang sudah ada
    POST: Menyimpan perubahan data ke database
    """
    try:
        conn = koneksi()
        if conn is None:
            flash("Gagal terhubung ke database!", "danger")
            return redirect(url_for("index"))

        cursor = conn.cursor()

        if request.method == "POST":
            nama    = request.form["nama"]
            jabatan = request.form["jabatan"]
            gaji    = request.form["gaji"]
            no_telp = request.form["no_telp"]

            sql = "UPDATE karyawan SET nama=%s, jabatan=%s, gaji=%s, no_telp=%s WHERE id=%s"
            cursor.execute(sql, (nama, jabatan, gaji, no_telp, id))
            conn.commit()
            conn.close()

            flash("Data karyawan berhasil diupdate!", "success")
            return redirect(url_for("index"))

        cursor.execute("SELECT * FROM karyawan WHERE id=%s", (id,))
        data = cursor.fetchone()
        conn.close()

        if data is None:
            flash("Data karyawan tidak ditemukan!", "danger")
            return redirect(url_for("index"))

        return render_template("edit.html", karyawan=data)

    except Error as e:
        flash(f"Error mengubah data: {e}", "danger")
        return redirect(url_for("index"))


# ================================================
# DELETE - Menghapus data karyawan
# ================================================
@app.route("/hapus/<int:id>")
def hapus(id):
    """
    Route untuk menghapus data karyawan berdasarkan ID.
    """
    try:
        conn = koneksi()
        if conn is None:
            flash("Gagal terhubung ke database!", "danger")
            return redirect(url_for("index"))

        cursor = conn.cursor()
        cursor.execute("DELETE FROM karyawan WHERE id=%s", (id,))
        conn.commit()
        conn.close()

        flash("Karyawan berhasil dihapus!", "danger")

    except Error as e:
        flash(f"Error menghapus data: {e}", "danger")

    return redirect(url_for("index"))


# ================================================
# JALANKAN APLIKASI
# ================================================
import os

if __name__ == "__main__":
    setup_database()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)