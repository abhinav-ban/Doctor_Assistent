-- MediCore Hospital Management System
-- MySQL Schema

CREATE DATABASE IF NOT EXISTS medicore_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE medicore_db;

-- ─── Users ───────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(200) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('patient', 'doctor', 'admin') NOT NULL DEFAULT 'patient',
    avatar_url VARCHAR(500),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ─── Patients ─────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    phone VARCHAR(20),
    dob DATE,
    gender ENUM('male', 'female', 'other'),
    blood_group VARCHAR(5),
    address TEXT,
    emergency_contact VARCHAR(150),
    emergency_phone VARCHAR(20),
    allergies TEXT,
    chronic_conditions TEXT,
    condition_severity ENUM('stable', 'moderate', 'critical') DEFAULT 'stable',
    insurance_provider VARCHAR(150),
    insurance_number VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ─── Doctors ──────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS doctors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    specialization VARCHAR(150) NOT NULL DEFAULT 'General Physician',
    license_no VARCHAR(100),
    hospital VARCHAR(200) DEFAULT 'MediCore Hospital',
    phone VARCHAR(20),
    experience_years INT DEFAULT 0,
    qualification VARCHAR(200),
    consultation_fee DECIMAL(10,2) DEFAULT 500.00,
    available_days VARCHAR(100) DEFAULT 'Mon,Tue,Wed,Thu,Fri',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ─── Doctor-Patient Relationship ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS doctor_patient (
    id INT AUTO_INCREMENT PRIMARY KEY,
    doctor_id INT NOT NULL,
    patient_id INT NOT NULL,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    UNIQUE KEY unique_dp (doctor_id, patient_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
);

-- ─── Appointments ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATETIME NOT NULL,
    duration_minutes INT DEFAULT 30,
    type ENUM('consultation', 'follow_up', 'emergency', 'checkup') DEFAULT 'consultation',
    status ENUM('scheduled', 'confirmed', 'completed', 'cancelled', 'no_show') DEFAULT 'scheduled',
    reason TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

-- ─── Reports ──────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    report_type ENUM('lab', 'imaging', 'general', 'discharge', 'consultation') DEFAULT 'general',
    diagnosis TEXT,
    findings TEXT,
    recommendations TEXT,
    bp_systolic INT,
    bp_diastolic INT,
    heart_rate INT,
    temperature DECIMAL(4,1),
    weight DECIMAL(5,2),
    height DECIMAL(5,2),
    spo2 INT,
    blood_sugar INT,
    file_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

-- ─── Prescriptions ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS prescriptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    prescription_date DATE NOT NULL DEFAULT (CURDATE()),
    medicines JSON,   -- [{name, dosage, frequency, duration, instructions}]
    diagnosis TEXT,
    advice TEXT,
    next_visit DATE,
    status ENUM('active', 'completed', 'cancelled') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

-- ─── Lab Orders ───────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS lab_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    tests JSON,  -- [{test_name, priority, notes}]
    status ENUM('pending', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    ordered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    result_url VARCHAR(500),
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

-- ─── Doctor Notes (SOAP) ──────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS clinical_notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    note_type ENUM('SOAP', 'progress', 'discharge', 'referral') DEFAULT 'SOAP',
    subjective TEXT,
    objective TEXT,
    assessment TEXT,
    plan TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

-- ─── Alerts ───────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    doctor_id INT NOT NULL,
    patient_id INT,
    alert_type ENUM('critical_lab', 'follow_up_due', 'medication_alert', 'appointment_reminder', 'general') DEFAULT 'general',
    title VARCHAR(200) NOT NULL,
    message TEXT,
    severity ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

-- ─── Sample Data ──────────────────────────────────────────────────────────────

-- Sample Doctor
INSERT IGNORE INTO users (id, name, email, password_hash, role) VALUES
(1, 'Dr. Priya Sharma', 'doctor@medicore.in', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/Lek0P6NJi5n.vHfQK', 'doctor');

INSERT IGNORE INTO doctors (user_id, specialization, license_no, hospital, phone, experience_years, qualification)
VALUES (1, 'Cardiologist', 'MCI/2015/54321', 'MediCore Hospital, Delhi', '9876543210', 12, 'MBBS, MD (Cardiology)');

-- Sample Patients
INSERT IGNORE INTO users (id, name, email, password_hash, role) VALUES
(2, 'Rahul Verma', 'patient@medicore.in', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/Lek0P6NJi5n.vHfQK', 'patient'),
(3, 'Anjali Singh', 'anjali@medicore.in', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/Lek0P6NJi5n.vHfQK', 'patient'),
(4, 'Mohammed Khan', 'khan@medicore.in', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/Lek0P6NJi5n.vHfQK', 'patient');

-- Note: default password for all sample users is "password123"

INSERT IGNORE INTO patients (user_id, phone, dob, gender, blood_group, address, allergies, chronic_conditions, condition_severity)
VALUES
(2, '9811223344', '1985-06-15', 'male', 'O+', 'A-45 Rajouri Garden, Delhi', 'Penicillin', 'Hypertension, Diabetes Type 2', 'moderate'),
(3, '9922334455', '1992-03-22', 'female', 'B+', 'C-12 Lajpat Nagar, Delhi', NULL, NULL, 'stable'),
(4, '9933445566', '1975-11-08', 'male', 'A+', 'Sector 15, Noida', 'Aspirin', 'Heart Disease, Hypertension', 'critical');

-- Doctor-Patient assignments
INSERT IGNORE INTO doctor_patient (doctor_id, patient_id)
SELECT d.id, p.id FROM doctors d, patients p WHERE d.user_id = 1 AND p.user_id IN (2,3,4);

-- Sample appointments
INSERT IGNORE INTO appointments (patient_id, doctor_id, appointment_date, type, status, reason)
SELECT p.id, d.id, DATE_ADD(NOW(), INTERVAL 2 DAY), 'follow_up', 'scheduled', 'Follow-up for hypertension'
FROM patients p, doctors d WHERE p.user_id = 2 AND d.user_id = 1;

-- Sample alerts
INSERT IGNORE INTO alerts (doctor_id, patient_id, alert_type, title, message, severity)
SELECT d.id, p.id, 'critical_lab', 'Critical Lab Result', 'HbA1c level critically high: 9.2%', 'critical'
FROM doctors d, patients p WHERE d.user_id = 1 AND p.user_id = 4;

INSERT IGNORE INTO alerts (doctor_id, patient_id, alert_type, title, message, severity)
SELECT d.id, p.id, 'follow_up_due', 'Follow-up Overdue', 'Patient follow-up overdue by 5 days', 'high'
FROM doctors d, patients p WHERE d.user_id = 1 AND p.user_id = 2;
