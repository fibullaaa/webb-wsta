from flask import Flask, render_template, jsonify, request, session, redirect
import sqlite3, os
from pathlib import Path

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "wafara-secret-2024")

DB_NAME = "bromo.db"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "bromo2024")


# =========================
# DATABASE
# =========================
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    # Destinations
    cur.execute("""
        CREATE TABLE IF NOT EXISTS destinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            short_desc TEXT,
            description TEXT,
            image_url TEXT,
            vibe TEXT,
            best_time TEXT,
            difficulty TEXT,
            altitude TEXT,
            crowd_level TEXT,
            temp TEXT,
            rating REAL DEFAULT 4.8,
            location TEXT,
            price TEXT
        )
    """)

    # Packages
    cur.execute("""
        CREATE TABLE IF NOT EXISTS packages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination_id INTEGER,
            name TEXT NOT NULL,
            price TEXT,
            duration TEXT,
            description TEXT,
            FOREIGN KEY(destination_id) REFERENCES destinations(id)
        )
    """)

    # Bookings — dengan kolom status & total_price
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT,
            destination_id INTEGER,
            package_name TEXT,
            travel_date TEXT,
            people INTEGER,
            notes TEXT,
            status TEXT DEFAULT 'new',
            total_price REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(destination_id) REFERENCES destinations(id)
        )
    """)

    # Tambah kolom jika DB lama belum punya status / total_price
    for col, defn in [("status", "TEXT DEFAULT 'new'"), ("total_price", "REAL DEFAULT 0")]:
        try:
            cur.execute(f"ALTER TABLE bookings ADD COLUMN {col} {defn}")
        except Exception:
            pass  # kolom sudah ada, skip

    # Reviews
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination_id INTEGER,
            name TEXT NOT NULL,
            rating INTEGER DEFAULT 5,
            comment TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(destination_id) REFERENCES destinations(id)
        )
    """)

    # Gallery
    cur.execute("""
        CREATE TABLE IF NOT EXISTS gallery (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination_id INTEGER,
            image_url TEXT,
            caption TEXT,
            FOREIGN KEY(destination_id) REFERENCES destinations(id)
        )
    """)

    conn.commit()

    # Seed destinations if empty
    count = cur.execute("SELECT COUNT(*) FROM destinations").fetchone()[0]
    if count == 0:
        seed_data(cur)
        conn.commit()

    conn.close()


def seed_data(cur):
    destinations = [
        (
            "Penanjakan 1",
            "Spot sunrise paling ikonik di kawasan Bromo.",
            "Penanjakan 1 adalah viewpoint paling terkenal untuk menikmati sunrise dengan lautan awan dan siluet gunung-gunung di kawasan Taman Nasional Bromo Tengger Semeru. Tempat ini cocok untuk pemburu sunrise, pecinta fotografi, dan traveler yang ingin pengalaman epik dari pagi buta.",
            "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?q=80&w=1600&auto=format&fit=crop",
            "Sunrise Hunter",
            "03.30 - 06.00",
            "Mudah",
            "2.770 mdpl",
            "Ramai",
            "6°C - 12°C",
            4.9,
            "Bromo, Jawa Timur",
            "Mulai 150K"
        ),
        (
            "Kawah Bromo",
            "Jantung utama petualangan di Gunung Bromo.",
            "Kawah Bromo menawarkan pengalaman paling ikonik: mendekati bibir kawah aktif dengan lanskap dramatis dan nuansa vulkanik yang sangat khas. Tempat ini memberikan pengalaman yang kuat dan berkesan bagi pengunjung.",
            "https://images.unsplash.com/photo-1518509562904-e7ef99cdcc86?q=80&w=1600&auto=format&fit=crop",
            "Adventure",
            "06.00 - 09.00",
            "Sedang",
            "2.329 mdpl",
            "Sedang",
            "8°C - 15°C",
            4.8,
            "Bromo, Jawa Timur",
            "Mulai 175K"
        ),
        (
            "Bukit Teletubbies",
            "Hamparan bukit hijau yang fotogenik dan tenang.",
            "Bukit Teletubbies menghadirkan suasana berbeda dari Bromo: lembut, hijau, dan sangat cocok untuk sesi foto santai, konten visual, atau perjalanan keluarga.",
            "https://images.unsplash.com/photo-1501785888041-af3ef285b470?q=80&w=1600&auto=format&fit=crop",
            "Scenic Photography",
            "07.00 - 10.00",
            "Mudah",
            "2.100 mdpl",
            "Sepi",
            "10°C - 18°C",
            4.7,
            "Bromo, Jawa Timur",
            "Mulai 120K"
        ),
        (
            "Pasir Berbisik",
            "Lautan pasir luas dengan vibe sinematik.",
            "Pasir Berbisik adalah area padang pasir luas yang menjadi salah satu ikon Bromo. Cocok untuk jeep tour, foto cinematic, dan pengalaman berkendara yang unik.",
            "https://images.unsplash.com/photo-1506744038136-46273834b3fb?q=80&w=1600&auto=format&fit=crop",
            "Cinematic Escape",
            "06.30 - 09.30",
            "Mudah",
            "2.200 mdpl",
            "Sedang",
            "9°C - 16°C",
            4.8,
            "Bromo, Jawa Timur",
            "Mulai 130K"
        ),
        (
            "Bukit Kingkong",
            "Alternatif sunrise point dengan view yang lebih intimate.",
            "Bukit Kingkong cocok untuk traveler yang ingin menikmati sunrise Bromo dengan suasana yang sedikit lebih tenang dibanding Penanjakan 1.",
            "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?q=80&w=1600&auto=format&fit=crop",
            "Sunrise Hunter",
            "04.00 - 06.00",
            "Mudah",
            "2.600 mdpl",
            "Sedang",
            "7°C - 13°C",
            4.7,
            "Bromo, Jawa Timur",
            "Mulai 145K"
        ),
        (
            "Pura Luhur Poten",
            "Sentuhan budaya di tengah lautan pasir Bromo.",
            "Pura Luhur Poten adalah titik budaya penting di kawasan Bromo yang menampilkan identitas masyarakat Tengger. Cocok untuk traveler yang suka wisata budaya dan suasana spiritual.",
            "https://images.unsplash.com/photo-1500534623283-312aade485b7?q=80&w=1600&auto=format&fit=crop",
            "Cultural Escape",
            "07.00 - 10.00",
            "Mudah",
            "2.100 mdpl",
            "Sepi",
            "10°C - 17°C",
            4.6,
            "Bromo, Jawa Timur",
            "Mulai 110K"
        )
    ]

    cur.executemany("""
        INSERT INTO destinations (
            name, short_desc, description, image_url, vibe, best_time,
            difficulty, altitude, crowd_level, temp, rating, location, price
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, destinations)

    packages = [
        (1, "Sunrise Premium Penanjakan", "350000", "1 Hari", "Trip sunrise ikonik ke Penanjakan dan spot utama."),
        (1, "Penanjakan VIP Experience", "650000", "1 Hari", "Paket VIP dengan jeep private, guide expert, dan drone."),
        (2, "Crater Adventure", "425000", "1 Hari", "Eksplorasi kawah, pasir berbisik, dan area sekitar."),
        (3, "Teletubbies Photography Tour", "390000", "1 Hari", "Trip santai dengan fokus spot foto terbaik."),
        (4, "Desert Adventure", "200000", "1 Hari", "Tour jeep dengan pengalaman visual paling estetik."),
        (5, "Kingkong Photo Tour", "275000", "1 Hari", "Sunrise trip yang lebih tenang dan nyaman."),
        (6, "Cultural Bromo Journey", "300000", "1 Hari", "Eksplorasi budaya Tengger dan area sakral Bromo."),
        (1, "Full Bromo Adventure", "1200000", "1 Hari", "Paket lengkap semua destinasi utama Bromo.")
    ]
    cur.executemany("""
        INSERT INTO packages (destination_id, name, price, duration, description)
        VALUES (?, ?, ?, ?, ?)
    """, packages)


# =========================
# DEST EXTRAS
# =========================
DEST_EXTRAS = {
    1: {
        "subtitle": "Titik terbaik menyaksikan matahari terbit di atas lautan awan",
        "why_visit": "Kalau kamu hanya bisa pilih satu spot di Bromo, ini jawabannya. View-nya tidak ada tandingannya.",
        "best_photo_spot": "Pagar tepi viewpoint menghadap ke timur saat langit mulai oranye.",
        "best_moment": "05.00 - 05.35 saat matahari muncul perlahan di antara gunung.",
        "special": "Kombinasi lautan awan, siluet gunung Semeru, dan warna langit fajar yang dramatis.",
        "bring": ["Jaket tebal", "Senter", "Kamera", "Tripod", "Sarung tangan"],
        "timeline": [
            "03:00 — Berangkat dari penginapan",
            "04:00 — Tiba di area parkir",
            "04:30 — Jalan menuju viewpoint",
            "05:00 — Sunrise session dimulai",
            "06:00 — Foto bebas dan nikmati suasana"
        ],
        "tips": [
            "Datang sebelum pukul 04.30 untuk dapat posisi terbaik",
            "Bawa jaket super tebal, suhu bisa 2-5°C",
            "Gunakan tripod untuk foto sunrise yang tajam"
        ]
    },
    2: {
        "subtitle": "Berdiri di bibir kawah aktif Gunung Bromo yang legendaris",
        "why_visit": "Pengalaman mendekati kawah aktif yang akan kamu ingat seumur hidup.",
        "best_photo_spot": "Tangga menuju kawah dengan background asap kawah.",
        "best_moment": "06.30 - 08.30 saat asap kawah paling dramatis.",
        "special": "Suara gemuruh dan asap kawah yang naik memberikan nuansa petualangan nyata.",
        "bring": ["Sepatu nyaman", "Masker", "Air minum", "Topi", "Kamera"],
        "timeline": [
            "06:00 — Tiba di area pasir",
            "06:30 — Jalan / naik kuda ke tangga",
            "07:00 — Naik menuju bibir kawah",
            "08:00 — Eksplor area sekitar",
            "08:30 — Kembali ke jeep"
        ],
        "tips": [
            "Gunakan masker karena area cukup berdebu",
            "Pilih sepatu yang nyaman untuk jalan naik",
            "Hindari terlalu mepet bibir kawah"
        ]
    },
    3: {
        "subtitle": "Bukit hijau yang lembut dan sangat fotogenik",
        "why_visit": "Kalau kamu suka pemandangan yang tenang, lembut, dan estetik, ini salah satu spot paling satisfying di Bromo.",
        "best_photo_spot": "Jalur bukit kecil dengan background hamparan hijau.",
        "best_moment": "07.30 - 09.00 saat cahaya pagi masih lembut.",
        "special": "Kontras hijau bukit dengan area vulkanik Bromo membuat spot ini unik.",
        "bring": ["Topi", "Air minum", "Kamera", "Sepatu ringan", "Kacamata hitam"],
        "timeline": [
            "07:00 — Tiba di area bukit",
            "07:30 — Foto dan eksplor jalur pendek",
            "08:15 — Nikmati pemandangan terbuka",
            "09:00 — Lanjut ke destinasi lain"
        ],
        "tips": [
            "Cocok untuk outfit foto yang clean dan natural",
            "Datang pagi agar cahaya lebih bagus",
            "Jangan buang sampah sembarangan"
        ]
    },
    4: {
        "subtitle": "Lautan pasir luas dengan rasa petualangan yang sinematik",
        "why_visit": "Tempat ini bikin perjalanan terasa besar, luas, dan cinematic banget.",
        "best_photo_spot": "Jejak jeep di pasir saat cahaya pagi miring.",
        "best_moment": "06.30 - 08.30 untuk shadow dan tone terbaik.",
        "special": "Salah satu area paling iconic untuk visual jeep tour Bromo.",
        "bring": ["Masker", "Kacamata", "Kamera", "Jaket tipis", "Sepatu tertutup"],
        "timeline": [
            "06:30 — Masuk area pasir",
            "07:00 — Jeep photo stop",
            "07:30 — Eksplor sudut paling luas",
            "08:15 — Ambil foto cinematic",
            "08:45 — Kembali lanjut trip"
        ],
        "tips": [
            "Masker wajib kalau sedang kering dan berangin",
            "Cocok untuk foto wide angle",
            "Pagi hari paling enak untuk visual"
        ]
    },
    5: {
        "subtitle": "Sunrise point alternatif dengan suasana yang lebih santai",
        "why_visit": "Cocok kalau kamu ingin sunrise Bromo yang tetap indah tapi tidak terlalu hectic.",
        "best_photo_spot": "Area pagar depan dengan siluet gunung di kejauhan.",
        "best_moment": "05.00 - 05.35",
        "special": "Memberi pengalaman sunrise yang lebih intimate.",
        "bring": ["Jaket", "Kamera", "Air minum", "Sarung tangan", "Masker"],
        "timeline": [
            "03:45 — Berangkat",
            "04:40 — Tiba di bukit",
            "05:10 — Sunrise session",
            "06:00 — Foto suasana pagi",
            "06:30 — Lanjut ke area kawah"
        ],
        "tips": [
            "Cocok untuk traveler yang ingin sunrise lebih santai",
            "Tetap datang lebih awal",
            "Bawa tripod kalau mau foto sunrise"
        ]
    },
    6: {
        "subtitle": "Ruang budaya dan spiritual di tengah lanskap vulkanik",
        "why_visit": "Memberi sisi lain dari Bromo yang tidak hanya visual, tapi juga punya kedalaman budaya.",
        "best_photo_spot": "Sudut pura dengan background lautan pasir.",
        "best_moment": "07.00 - 09.00",
        "special": "Salah satu identitas penting budaya Tengger di kawasan Bromo.",
        "bring": ["Pakaian sopan", "Kamera", "Topi", "Air minum", "Masker"],
        "timeline": [
            "07:00 — Tiba di area pura",
            "07:20 — Eksplor sisi arsitektur",
            "08:00 — Foto dan menikmati suasana",
            "08:45 — Lanjut ke spot berikutnya"
        ],
        "tips": [
            "Hormati area dan suasana sakral",
            "Cocok untuk wisata santai dan reflektif",
            "Datang pagi untuk suasana terbaik"
        ]
    }
}


# =========================
# ROUTES — PUBLIC
# =========================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/destinations")
def api_destinations():
    conn = get_db()
    rows = conn.execute("SELECT * FROM destinations ORDER BY id ASC").fetchall()
    conn.close()

    data = []
    for row in rows:
        item = dict(row)
        item["extras"] = DEST_EXTRAS.get(row["id"], {})
        data.append(item)
    return jsonify(data)


@app.route("/api/destination/<int:dest_id>")
def api_destination_detail(dest_id):
    conn = get_db()
    dest = conn.execute("SELECT * FROM destinations WHERE id=?", (dest_id,)).fetchone()
    gallery = conn.execute("SELECT * FROM gallery WHERE destination_id=?", (dest_id,)).fetchall()
    packages = conn.execute("SELECT * FROM packages WHERE destination_id=?", (dest_id,)).fetchall()
    reviews = conn.execute("""
        SELECT * FROM reviews
        WHERE destination_id=?
        ORDER BY id DESC
    """, (dest_id,)).fetchall()
    conn.close()

    if not dest:
        return jsonify({"error": "Destination not found"}), 404

    result = dict(dest)
    result["extras"] = DEST_EXTRAS.get(dest_id, {})
    result["gallery"] = [dict(x) for x in gallery]
    result["packages"] = [dict(x) for x in packages]
    result["reviews"] = [dict(x) for x in reviews]
    return jsonify(result)


@app.route("/api/reviews", methods=["POST"])
def add_review():
    data = request.get_json()
    destination_id = data.get("destination_id")
    name = data.get("name")
    rating = data.get("rating", 5)
    comment = data.get("comment", "")

    if not destination_id or not name:
        return jsonify({"error": "Data tidak lengkap"}), 400

    conn = get_db()
    conn.execute("""
        INSERT INTO reviews (destination_id, name, rating, comment)
        VALUES (?, ?, ?, ?)
    """, (destination_id, name, rating, comment))
    conn.commit()
    conn.close()

    return jsonify({"message": "Review berhasil ditambahkan"})


@app.route("/api/book", methods=["POST"])
def book_trip():
    data = request.get_json()
    full_name = data.get("full_name")
    phone = data.get("phone")
    destination_id = data.get("destination_id")
    package_name = data.get("package_name")
    travel_date = data.get("travel_date")
    people = data.get("people", 1)
    notes = data.get("notes", "")
    total_price = data.get("total_price", 0)

    if not full_name or not destination_id:
        return jsonify({"error": "Nama dan destinasi wajib diisi"}), 400

    conn = get_db()
    conn.execute("""
        INSERT INTO bookings (full_name, phone, destination_id, package_name, travel_date, people, notes, total_price)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (full_name, phone, destination_id, package_name, travel_date, people, notes, total_price))
    conn.commit()
    conn.close()

    return jsonify({"message": "Booking berhasil dikirim!"})


@app.route("/api/compare")
def compare_destinations():
    ids = request.args.get("ids", "")
    id_list = [x.strip() for x in ids.split(",") if x.strip().isdigit()]

    if not id_list:
        return jsonify([])

    placeholders = ",".join(["?"] * len(id_list))
    conn = get_db()
    rows = conn.execute(
        f"SELECT * FROM destinations WHERE id IN ({placeholders})", id_list
    ).fetchall()
    conn.close()

    result = []
    for row in rows:
        item = dict(row)
        item["extras"] = DEST_EXTRAS.get(row["id"], {})
        result.append(item)

    return jsonify(result)


# =========================
# ROUTES — ADMIN
# =========================
@app.route("/admin")
def admin_dashboard():
    if not session.get("admin"):
        return render_template("admin.html", error=None, bookings=[], destinations=[])

    conn = get_db()
    bookings = conn.execute("""
        SELECT b.*, d.name as dest_name FROM bookings b
        LEFT JOIN destinations d ON b.destination_id = d.id ORDER BY b.id DESC
    """).fetchall()
    destinations = conn.execute("SELECT * FROM destinations ORDER BY id ASC").fetchall()
    conn.close()

    bl = [dict(r) for r in bookings]
    for b in bl:
        if not b.get("status"):
            b["status"] = "new"

    return render_template("admin.html", bookings=bl, destinations=[dict(d) for d in destinations])


@app.route("/admin/login", methods=["POST"])
def admin_login():
    if request.form.get("password", "") == ADMIN_PASSWORD:
        session["admin"] = True
        return redirect("/admin")
    return render_template("admin.html", error="Password salah.", bookings=[], destinations=[])


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect("/admin")


@app.route("/admin/booking/<int:bid>/status", methods=["POST"])
def update_booking_status(bid):
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400
    status = data.get("status", "new")
    if status not in ("new", "confirmed", "cancelled"):
        return jsonify({"error": "Status tidak valid"}), 400
    conn = get_db()
    conn.execute("UPDATE bookings SET status=? WHERE id=?", (status, bid))
    conn.commit()
    conn.close()
    return jsonify({"message": "OK"})


@app.route("/admin/booking/<int:bid>/delete", methods=["POST"])
def delete_booking(bid):
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    conn = get_db()
    conn.execute("DELETE FROM bookings WHERE id=?", (bid,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Deleted"})


@app.route("/admin/destination/<int:did>/delete", methods=["POST"])
def delete_destination(did):
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    conn = get_db()
    conn.execute("DELETE FROM destinations WHERE id=?", (did,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Deleted"})


@app.route("/api/destinations/add", methods=["POST"])
def add_destination():
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"error": "Nama wajib diisi"}), 400

    price_raw = data.get("price", "")
    try:
        price_val = float(str(price_raw).replace(".", "").replace(",", "")) if price_raw else 0
    except (ValueError, TypeError):
        price_val = 0

    conn = get_db()
    conn.execute(
        "INSERT INTO destinations (name, short_desc, image_url, price, rating, location) VALUES (?, ?, ?, ?, 4.5, 'Bromo, Jawa Timur')",
        (name, data.get("short_desc", ""), data.get("image_url", ""), str(price_raw))
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Berhasil ditambahkan"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)