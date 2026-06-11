from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import psycopg2.errors
import os
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

db_initialized = False


def get_db():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST"),
        port=os.environ.get("DB_PORT", 5432),
        database=os.environ.get("DB_NAME"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
    )


def init_db():
    retries = 10
    delay = 10
    for attempt in range(1, retries + 1):
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS mahasiswa (
                    id SERIAL PRIMARY KEY,
                    nim VARCHAR(20) UNIQUE NOT NULL,
                    nama VARCHAR(100) NOT NULL,
                    jurusan VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL
                )
            """)
            conn.commit()
            cur.close()
            conn.close()
            logger.info("DB initialized successfully!")
            return
        except Exception as e:
            logger.warning(f"Attempt {attempt}/{retries}: DB not ready - {e}")
            if attempt < retries:
                time.sleep(delay)
    raise Exception(f"Could not connect to DB after {retries} attempts")


@app.before_request
def handle_db_initialization():
    global db_initialized
    if request.path == "/health":
        return
    if not db_initialized:
        logger.info("Triggering database initialization via incoming request...")
        init_db()
        db_initialized = True


@app.route("/health", methods=["GET"])
def health():
    try:
        conn = get_db()
        conn.close()
        return jsonify({"status": "ok", "db": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "error", "db": str(e)}), 503


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body harus JSON"}), 400

    required = ["nim", "nama", "jurusan", "email"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify(
            {"error": f"Field berikut wajib diisi: {', '.join(missing)}"}
        ), 400

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO mahasiswa (nim, nama, jurusan, email) VALUES (%s, %s, %s, %s)",
            (data["nim"], data["nama"], data["jurusan"], data["email"]),
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"message": "Registrasi berhasil"}), 201
    except psycopg2.errors.UniqueViolation:
        return jsonify({"error": "NIM atau email sudah terdaftar"}), 409
    except Exception as e:
        logger.error(f"Register error: {e}")
        return jsonify({"error": "Terjadi kesalahan server"}), 500


@app.route("/mahasiswa", methods=["GET"])
def get_mahasiswa():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT nim, nama, jurusan, email FROM mahasiswa ORDER BY id DESC")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify(
            [
                {"nim": r[0], "nama": r[1], "jurusan": r[2], "email": r[3]}
                for r in rows
            ]  # ← list []
        ), 200
    except Exception as e:
        logger.error(f"Get mahasiswa error: {e}")
        return jsonify({"error": "Terjadi kesalahan server"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
