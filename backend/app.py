from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import psycopg2.errors
import psycopg2.pool as pg_pool
import os
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

pool: pg_pool.SimpleConnectionPool


def create_pool(retries=10, delay=10):
    for attempt in range(1, retries + 1):
        try:
            p = pg_pool.SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                host=os.environ.get("DB_HOST"),
                port=os.environ.get("DB_PORT", 5432),
                database=os.environ.get("DB_NAME"),
                user=os.environ.get("DB_USER"),
                password=os.environ.get("DB_PASSWORD"),
            )
            logger.info("Connection pool created successfully!")
            return p
        except Exception as e:
            logger.warning(f"Attempt {attempt}/{retries}: DB not ready - {e}")
            if attempt < retries:
                time.sleep(delay)
    raise Exception(f"Could not connect to DB after {retries} attempts")


def init_db():
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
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
        logger.info("DB initialized successfully!")
    finally:
        pool.putconn(conn)


with app.app_context():
    pool = create_pool()
    init_db()


@app.route("/health", methods=["GET"])
def health():
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
        return jsonify({"status": "ok", "db": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "error", "db": str(e)}), 503
    finally:
        pool.putconn(conn)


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

    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO mahasiswa (nim, nama, jurusan, email) VALUES (%s, %s, %s, %s)",
                (data["nim"], data["nama"], data["jurusan"], data["email"]),
            )
        conn.commit()
        return jsonify({"message": "Registrasi berhasil"}), 201
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        return jsonify({"error": "NIM atau email sudah terdaftar"}), 409
    except Exception as e:
        conn.rollback()
        logger.error(f"Register error: {e}")
        return jsonify({"error": "Terjadi kesalahan server"}), 500
    finally:
        pool.putconn(conn)


@app.route("/mahasiswa", methods=["GET"])
def get_mahasiswa():
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT nim, nama, jurusan, email FROM mahasiswa ORDER BY id DESC"
            )
            rows = cur.fetchall()
        return jsonify(
            [{"nim": r[0], "nama": r[1], "jurusan": r[2], "email": r[3]} for r in rows]
        ), 200
    except Exception as e:
        logger.error(f"Get mahasiswa error: {e}")
        return jsonify({"error": "Terjadi kesalahan server"}), 500
    finally:
        pool.putconn(conn)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
