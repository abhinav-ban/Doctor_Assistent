# IntelliCare - Doctor Assistant & Hospital Management System

[![Demo](https://img.shields.io/badge/Live_Demo-00c2a8?style=for-the-badge&logo=vercel&logoColor=white)](https://your-deployed-url.com)
[![Backend](https://img.shields.io/badge/Backend-Flask%20+MySQL-00c2a8?style=flat&logo=flask&logoColor=white)](https://localhost:5000)
[![Frontend](https://img.shields.io/badge/Frontend-HTML/CSS/JS%20+Chart.js-4a90e2?style=flat&logo=html5&logoColor=white)](index.html)

## 🚀 Overview

**IntelliCare** is a modern, full-stack hospital management and doctor assistant platform connecting patients and doctors with intelligent tools for seamless healthcare delivery. Built with a responsive dark-themed UI, it provides role-based dashboards, real-time patient monitoring, digital prescriptions, lab orders, clinical notes, and an AI assistant for clinical decision support.

### Key Features
- **Dual Role System**: Separate dashboards for **Patients** (vitals trends, medications, appointments, health reports) and **Doctors** (patient lists, stats, prescriptions, SOAP notes, lab orders).
- **Authentication**: JWT-secured register/login for patients/doctors with profile management.
- **Real-time Dashboards**:
  - Doctor: Patient vitals/conditions, stats (critical patients, appointments), alerts.
  - Patient: Vitals charts, health scores, medication reminders.
- **Clinical Tools**:
  - Digital prescription writer (Rx pad).
  - Lab orders with priority tracking.
  - SOAP clinical notes.
  - Comprehensive health reports with vitals/timeline.
- **Data Management**: MySQL database with patients, doctors, appointments, reports, prescriptions, alerts.
- **AI Assistant**: Interactive modal for drug interactions, HbA1c interpretation, BP protocols, statin guidelines.
- **Charts & Analytics**: Chart.js visualizations for vitals trends, patient flow, condition distribution.
- **Responsive Design**: Mobile-first dark theme with smooth animations.

## 🛠 Tech Stack
| Component | Technology |
|-----------|------------|
| **Backend** | Python Flask, MySQL, JWT (flask-jwt-extended), CORS, bcrypt |
| **Frontend** | Vanilla HTML/CSS/JS, Chart.js, CSS Grid/Flexbox |
| **Database** | MySQL (medicore_db) - 11+ tables with relationships |
| **Auth** | JWT tokens (24h expiry), role-based access |
| **Styling** | Custom CSS (Sora/IBM Plex fonts), dark theme (#0a0d14) |
| **API** | RESTful endpoints (/api/auth, /patients, /doctor/stats, etc.) |

## 📁 Project Structure
```
agent/
├── README.md              # This file
├── backend/
│   ├── app.py             # Flask API server
│   └── schema.sql         # MySQL database schema + sample data
└── frontend/
    └── index.html         # Full SPA (auth + dashboards)
```

## 🎯 Demo Credentials
| Role | Email | Password |
|------|-------|----------|
| **Doctor** | doctor@medicore.in | password123 |
| **Patient** | patient@medicore.in | password123 |

**Sample Data**: Dr. Priya Sharma (Cardiologist), patients Rahul Verma (Hypertension/Diabetes), Mohammed Khan (Critical cardiac), Anjali Singh.

## 🚀 Quick Start

### 1. Backend Setup
```bash
cd backend
# Create .env (or use defaults)
echo DB_HOST=localhost > .env
echo DB_USER=root >> .env
echo DB_PASSWORD=your_password >> .env
echo DB_NAME=medicore_db >> .env
echo JWT_SECRET_KEY=your_jwt_secret >> .env

# Setup MySQL
mysql -u root -p < schema.sql

# Install deps & run
pip install flask flask-cors flask-jwt-extended mysql-connector-python python-dotenv bcrypt
python app.py
```
**Backend runs on http://localhost:5000**

### 2. Frontend
```bash
# Open directly (no build needed)
# Backend must be running for API calls
open frontend/index.html  # or live server
```
**Frontend works standalone** with demo fallback if backend unavailable.

## 🖼 Screenshots

### Doctor Dashboard
![Doctor Overview](screenshots/doctor-dashboard.png)

### Patient Vitals
![Patient Dashboard](screenshots/patient-vitals.png)

### Prescription Pad
![Rx Pad](screenshots/prescription.png)

### AI Assistant
![AI Modal](screenshots/ai-assistant.png)

## 🌟 Features in Detail

### Doctor Features
- **Patient Prioritization**: Color-coded by condition severity (green/yellow/red).
- **Real-time Stats**: Total patients, critical alerts, today's appointments.
- **Clinical Workflow**: Rx writer, lab orders, SOAP notes, digital reports.
- **Alerts System**: Critical labs, overdue follow-ups, medication reminders.

### Patient Features
- **Health Tracking**: Vitals charts (BP, sugar, HR), health scores.
- **Medication Management**: Active/past meds with expiry tracking.
- **Appointment Booking**: Schedule with doctors, status updates.

### API Endpoints (OpenAPI ready)
```
POST /api/auth/register    # Patient/Doctor signup
POST /api/auth/login       # JWT login
GET  /api/auth/me          # User profile

GET  /api/patients/dashboard   # Patient vitals/reports
GET  /api/doctor/patients      # Doctor patient list
GET  /api/doctor/stats         # Doctor analytics
GET  /api/doctor/patient/:id/report  # Patient health record
```

## 🔮 Future Roadmap
- [ ] Video consultations (WebRTC)
- [ ] Payment integration
- [ ] Mobile app (React Native)
- [ ] ML predictions (disease risk)
- [ ] FHIR compliance
- [ ] Multi-hospital support

## 🤝 Contributing
1. Fork & clone
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push & PR

## 📄 License
MIT License - Free to use, modify, deploy.

---

**Built with ❤️ for modern healthcare** | Questions? [Open Issue](https://github.com/yourusername/doctor_asst/issues)
