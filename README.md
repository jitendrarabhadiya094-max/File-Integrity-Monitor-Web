# 🛡️ GUJJU CYBERX – File Integrity Monitor

### 🔐 Python | Flask | SQLite | SHA-256 | Cybersecurity

A web-based File Integrity Monitoring (FIM) application built using Python and Flask. It monitors files using SHA-256 cryptographic hashes and detects unauthorized or unexpected file changes.

---

## 📌 Project Overview

The GUJJU CYBERX File Integrity Monitor is a cybersecurity project designed to identify changes in files by comparing their SHA-256 hashes.

The application allows users to scan a monitored directory and identify:

- 🟢 NEW – Newly detected files
- 🟡 MODIFIED – Files whose contents have changed
- 🔴 DELETED – Files that have been removed
- 🔵 UNCHANGED – Files that remain unchanged

The application provides a web dashboard, activity logs, scan history, and downloadable security reports.

**Note:** File scanning is initiated manually through the dashboard.

---

## ✨ Features

- SHA-256 File Hashing
- File Integrity Monitoring
- NEW / MODIFIED / DELETED / UNCHANGED Detection
- Web-Based Dashboard
- SQLite Database Integration
- Activity Logs
- Scan History
- PDF Security Reports
- CSV Report Export
- Application Settings Page
- CSRF Protection
- HTTP Security Headers
- Content Security Policy (CSP)
- Symbolic Link Protection

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Flask | Web Framework |
| SQLite | Database |
| HTML5 | Web Structure |
| CSS3 | User Interface |
| JavaScript | Frontend Functionality |
| SHA-256 | File Integrity Verification |
| ReportLab | PDF Report Generation |
| Flask-WTF | CSRF Protection |
| Git | Version Control |
| Kali Linux | Development Environment |

---

## 📂 Project Structure

```text
File-Integrity-Monitor-Web/
│
├── app/
│   ├── core/
│   │   ├── hasher.py
│   │   ├── monitor.py
│   │   └── detector.py
│   │
│   ├── database/
│   │   └── db.py
│   │
│   ├── routes/
│   │   ├── dashboard.py
│   │   ├── activity_logs.py
│   │   ├── scan_history.py
│   │   ├── reports.py
│   │   ├── file_monitoring.py
│   │   └── settings.py
│   │
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   │
│   └── templates/
│
├── monitored_files/
├── tests/
├── requirements.txt
├── run.py
├── README.md
└── .gitignore
```

---

## ⚙️ Installation Guide

### 1. Clone the Repository

```bash
git clone https://github.com/jitendrarabhadiya094-max/File-Integrity-Monitor-Web.git
```

### 2. Open Project Directory

```bash
cd File-Integrity-Monitor-Web
```

### 3. Create Virtual Environment

```bash
python3 -m venv venv
```

### 4. Activate Virtual Environment

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root directory.

Add a secure secret key:

```env
SECRET_KEY=YOUR_GENERATED_SECRET_KEY
```

Generate a key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into `.env`.

**Important:** Never upload `.env` or secret keys to GitHub.

---

## 🚀 How to Run

Start the Flask application:

```bash
python run.py
```

Open your browser:

```text
http://127.0.0.1:5000/
```

Use the dashboard to start a manual file scan.

---

## 🔐 Security Features

- SHA-256 cryptographic hashing
- CSRF protection
- HTTPOnly session cookies
- SameSite cookie protection
- Content Security Policy
- X-Frame-Options protection
- X-Content-Type-Options protection
- Referrer Policy
- Permissions Policy
- Symbolic link handling
- Localhost-only development server

---

## 📊 Testing

The project has been manually tested for:

- NEW file detection
- MODIFIED file detection
- DELETED file detection
- UNCHANGED file detection
- SHA-256 hash generation
- Activity log recording
- Scan history recording
- PDF and CSV report exports
- CSRF protection
- HTTP security headers
- Symbolic link handling

---

## 🎯 Project Objective

The main objective of this project is to understand file integrity monitoring, cryptographic hashing, cybersecurity fundamentals, web application development, and security automation.

---

## 🔮 Future Improvements

- Real-time file monitoring
- Email security alerts
- Advanced threat detection
- User authentication and role management
- Enhanced security analytics
- Automated scheduled scans

---

## 👨‍💻 Developer

**GUJJU CYBERX**

Cybersecurity Learner | Ethical Hacking | Python | Kali Linux

---

## ⚠️ Disclaimer

This project is developed for educational purposes, cybersecurity learning, and authorized testing only.

---

**GUJJU CYBERX – Learn. Build. Secure.** 🛡️
