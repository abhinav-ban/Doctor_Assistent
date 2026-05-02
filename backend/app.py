from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import mysql.connector
from mysql.connector import Error
import bcrypt
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "medicore-super-secret-key-2024")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=24)
jwt = JWTManager(app)

# ─── DB Connection ──────────────────────────────────────────────────────────────
def get_db():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "@bhI8920"),
            database=os.getenv("DB_NAME", "medicore_db")
        )
        return conn
    except Error as e:
        print(f"DB Error: {e}")
        return None

# ─── Auth Routes ─────────────────────────────────────────────────────────────────

@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    required = ["name", "email", "password", "role"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    name = data["name"].strip()
    email = data["email"].strip().lower()
    password = data["password"]
    role = data["role"]  # "patient" or "doctor"

    if role not in ["patient", "doctor"]:
        return jsonify({"error": "Role must be 'patient' or 'doctor'"}), 400

    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    conn = get_db()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor(dictionary=True)

        # Check existing email
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({"error": "Email already registered"}), 409

        # Insert user
        cursor.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
            (name, email, hashed_pw, role)
        )
        user_id = cursor.lastrowid

        # Create role-specific profile
        if role == "patient":
            phone = data.get("phone", "")
            dob = data.get("dob", None)
            gender = data.get("gender", "")
            blood_group = data.get("blood_group", "")
            address = data.get("address", "")
            cursor.execute(
                """INSERT INTO patients (user_id, phone, dob, gender, blood_group, address)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (user_id, phone, dob, gender, blood_group, address)
            )
        elif role == "doctor":
            specialization = data.get("specialization", "General Physician")
            license_no = data.get("license_no", "")
            hospital = data.get("hospital", "MediCore Hospital")
            phone = data.get("phone", "")
            cursor.execute(
                """INSERT INTO doctors (user_id, specialization, license_no, hospital, phone)
                   VALUES (%s, %s, %s, %s, %s)""",
                (user_id, specialization, license_no, hospital, phone)
            )

        conn.commit()
        token = create_access_token(identity=str(user_id), additional_claims={"role": role, "name": name})
        return jsonify({
            "message": "Registration successful",
            "token": token,
            "user": {"id": user_id, "name": name, "email": email, "role": role}
        }), 201

    except Error as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    conn = get_db()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user or not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"].encode("utf-8")):
            return jsonify({"error": "Invalid email or password"}), 401

        token = create_access_token(
            identity=str(user["id"]),
            additional_claims={"role": user["role"], "name": user["name"]}
        )

        # Get profile info
        profile = {}
        if user["role"] == "doctor":
            cursor.execute("SELECT * FROM doctors WHERE user_id = %s", (user["id"],))
            profile = cursor.fetchone() or {}
        else:
            cursor.execute("SELECT * FROM patients WHERE user_id = %s", (user["id"],))
            profile = cursor.fetchone() or {}

        return jsonify({
            "token": token,
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "profile": {k: str(v) if v is not None else "" for k, v in profile.items()}
            }
        }), 200

    except Error as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


@app.route("/api/auth/me", methods=["GET"])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    conn = get_db()
    if not conn:
        return jsonify({"error": "DB error"}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, email, role, created_at FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({"error": "User not found"}), 404
        return jsonify({"user": user}), 200
    finally:
        cursor.close()
        conn.close()


# ─── Patient Routes ──────────────────────────────────────────────────────────────

@app.route("/api/patients/dashboard", methods=["GET"])
@jwt_required()
def patient_dashboard():
    user_id = get_jwt_identity()
    conn = get_db()
    if not conn:
        return jsonify({"error": "DB error"}), 500
    try:
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT u.name, u.email, p.*
            FROM users u
            JOIN patients p ON u.id = p.user_id
            WHERE u.id = %s
        """, (user_id,))
        patient = cursor.fetchone()

        cursor.execute("""
            SELECT r.*, u.name as doctor_name, d.specialization
            FROM reports r
            JOIN doctors d ON r.doctor_id = d.id
            JOIN users u ON d.user_id = u.id
            WHERE r.patient_id = %s
            ORDER BY r.created_at DESC LIMIT 5
        """, (patient["id"] if patient else 0,))
        recent_reports = cursor.fetchall()

        cursor.execute("""
            SELECT pr.*, u.name as doctor_name
            FROM prescriptions pr
            JOIN doctors d ON pr.doctor_id = d.id
            JOIN users u ON d.user_id = u.id
            WHERE pr.patient_id = %s
            ORDER BY pr.created_at DESC LIMIT 5
        """, (patient["id"] if patient else 0,))
        prescriptions = cursor.fetchall()

        cursor.execute("""
            SELECT a.*, u.name as doctor_name, d.specialization
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN users u ON d.user_id = u.id
            WHERE a.patient_id = %s AND a.appointment_date >= CURDATE()
            ORDER BY a.appointment_date ASC LIMIT 3
        """, (patient["id"] if patient else 0,))
        upcoming_appointments = cursor.fetchall()

        vitals_history = {
            "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
            "bp_systolic": [120, 125, 118, 130, 122, 119],
            "bp_diastolic": [80, 82, 78, 85, 80, 79],
            "heart_rate": [72, 75, 70, 78, 73, 71],
            "weight": [70, 71, 70.5, 72, 71.5, 71]
        }

        return jsonify({
            "patient": {k: str(v) if v is not None else "" for k, v in (patient or {}).items()},
            "recent_reports": [{k: str(v) if v is not None else "" for k, v in r.items()} for r in recent_reports],
            "prescriptions": [{k: str(v) if v is not None else "" for k, v in p.items()} for p in prescriptions],
            "upcoming_appointments": [{k: str(v) if v is not None else "" for k, v in a.items()} for a in upcoming_appointments],
            "vitals_history": vitals_history
        }), 200
    finally:
        cursor.close()
        conn.close()


# ─── Doctor Routes ───────────────────────────────────────────────────────────────

@app.route("/api/doctor/patients", methods=["GET"])
@jwt_required()
def get_doctor_patients():
    user_id = get_jwt_identity()
    conn = get_db()
    if not conn:
        return jsonify({"error": "DB error"}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id FROM doctors WHERE user_id = %s", (user_id,))
        doctor = cursor.fetchone()
        if not doctor:
            return jsonify({"error": "Doctor not found"}), 404

        cursor.execute("""
            SELECT p.*, u.name, u.email,
                   CASE
                       WHEN p.condition_severity = 'critical' THEN 'red'
                       WHEN p.condition_severity = 'moderate' THEN 'yellow'
                       ELSE 'green'
                   END as status_color
            FROM patients p
            JOIN users u ON p.user_id = u.id
            JOIN doctor_patient dp ON p.id = dp.patient_id
            WHERE dp.doctor_id = %s
            ORDER BY
                CASE p.condition_severity
                    WHEN 'critical' THEN 1
                    WHEN 'moderate' THEN 2
                    ELSE 3
                END
        """, (doctor["id"],))
        patients = cursor.fetchall()

        return jsonify({
            "patients": [{k: str(v) if v is not None else "" for k, v in p.items()} for p in patients]
        }), 200
    finally:
        cursor.close()
        conn.close()


@app.route("/api/doctor/patient/<int:patient_id>/report", methods=["GET"])
@jwt_required()
def get_patient_report(patient_id):
    conn = get_db()
    if not conn:
        return jsonify({"error": "DB error"}), 500
    try:
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT p.*, u.name, u.email
            FROM patients p JOIN users u ON p.user_id = u.id
            WHERE p.id = %s
        """, (patient_id,))
        patient = cursor.fetchone()

        cursor.execute("""
            SELECT pr.*, u.name as doctor_name
            FROM prescriptions pr
            JOIN doctors d ON pr.doctor_id = d.id
            JOIN users u ON d.user_id = u.id
            WHERE pr.patient_id = %s
            ORDER BY pr.created_at DESC
        """, (patient_id,))
        prescriptions = cursor.fetchall()

        cursor.execute("""
            SELECT r.*, u.name as doctor_name
            FROM reports r
            JOIN doctors d ON r.doctor_id = d.id
            JOIN users u ON d.user_id = u.id
            WHERE r.patient_id = %s
            ORDER BY r.created_at DESC
        """, (patient_id,))
        reports = cursor.fetchall()

        return jsonify({
            "patient": {k: str(v) if v is not None else "" for k, v in (patient or {}).items()},
            "prescriptions": [{k: str(v) if v is not None else "" for k, v in p.items()} for p in prescriptions],
            "reports": [{k: str(v) if v is not None else "" for k, v in r.items()} for r in reports]
        }), 200
    finally:
        cursor.close()
        conn.close()


@app.route("/api/doctor/stats", methods=["GET"])
@jwt_required()
def doctor_stats():
    user_id = get_jwt_identity()
    conn = get_db()
    if not conn:
        return jsonify({"error": "DB error"}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id FROM doctors WHERE user_id = %s", (user_id,))
        doctor = cursor.fetchone()
        if not doctor:
            return jsonify({"error": "Doctor not found"}), 404

        cursor.execute("SELECT COUNT(*) as total FROM doctor_patient WHERE doctor_id = %s", (doctor["id"],))
        total_patients = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) as today FROM appointments
            WHERE doctor_id = %s AND DATE(appointment_date) = CURDATE()
        """, (doctor["id"],))
        today_appointments = cursor.fetchone()["today"]

        cursor.execute("""
            SELECT COUNT(*) as critical FROM patients p
            JOIN doctor_patient dp ON p.id = dp.patient_id
            WHERE dp.doctor_id = %s AND p.condition_severity = 'critical'
        """, (doctor["id"],))
        critical_patients = cursor.fetchone()["critical"]

        return jsonify({
            "total_patients": total_patients,
            "today_appointments": today_appointments,
            "critical_patients": critical_patients,
            "pending_reports": 3
        }), 200
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
