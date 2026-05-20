# 🎓 Placement Portal Application

A full-stack campus recruitment management web app built with **Flask + SQLAlchemy + SQLite**, developed as part of the **Modern Application Development I** course project at **IIT Madras BS Degree Programme**.

---

## 📌 A Note on Commit History

This repository shows the project in a **single commit** — here's why.

During the course, I developed this app from scratch over several weeks on a **separate GitHub account linked to my institute email ID**, as required by the course submission process. That account has the full incremental commit history (Milestone 0 through Final Submission), which was tracked and reviewed by the course team.

After completing and submitting the project, I copied the final codebase to **this personal GitHub account** to keep all my work in one place — resulting in a single large commit here. The single commit reflects a **transfer of finished work**, not the development process itself.

---

## 💡 Problem Statement

Institutes managing campus placements often rely on spreadsheets, emails, and manual tracking — making it hard to coordinate company approvals, student applications, and placement records efficiently. This app solves that by giving every stakeholder their own role-based portal in one system.

---

## 🚀 Features

### 🔐 Authentication & Role-Based Access
- Unified login page for **Admin**, **Company**, and **Student** — role is determined automatically from the account type
- Separate registration flows for students and companies
- Admin is pre-seeded on first run (no registration needed)
- Company login gated behind admin approval; pending and rejected companies are blocked at login
- Blacklisted accounts are blocked at login with a clear error message

### 🛡️ Admin Portal
- Dashboard with live counts — students, approved companies, drives, and total applications
- Pending company registrations and pending drives surfaced directly on the dashboard for quick action
- Approve / reject company registrations
- Approve / reject / close placement drives submitted by companies
- Blacklist or unblacklist students and companies
- Edit student and company profiles directly
- Delete drives (cascades to all related applications)
- Search companies by name or industry
- Search students by name or email
- View all applicants per drive with the ability to update application statuses

### 🏢 Company Portal
- Register and await admin approval before accessing anything
- Dashboard showing total drives, active drives, total applications, and shortlisted count
- Create placement drives with job title, description, eligibility, required skills, experience, salary range, and deadline
- Each new drive goes through admin approval before students can see it
- Edit drives (submitted edits go back to pending for re-approval)
- Close or permanently delete drives
- View all applicants per drive with their profile details
- Update each applicant's status: **Applied → Shortlisted → Selected / Rejected / Waiting**

### 🎓 Student Portal
- Self-register with name, email, department, CGPA, skills, and resume link
- Dashboard showing applied count, shortlisted/selected count, and status-change notifications
- Browse all admin-approved, active placement drives
- Search drives by job title, required skills, or company name
- Apply to drives with one click (duplicate applications blocked automatically)
- View full application history with current status per drive, sorted by date
- Edit profile (CGPA, skills, resume link) at any time

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3, Flask |
| ORM | Flask-SQLAlchemy |
| Templating | Jinja2 |
| Frontend | HTML5, Bootstrap 5, Bootstrap Icons |
| Database | SQLite (auto-created on first run via `db.create_all()`) |
| Auth | Session-based |

> JavaScript is intentionally **not used for core logic** — a hard requirement of the course.

---

## 🗄️ Database Schema

Five models, created automatically on startup via SQLAlchemy:

```
User            — base account for all roles (admin, company, student); holds blacklist flag
Company         — company profile linked to a User; tracks approval status
Student         — student profile linked to a User; holds CGPA, dept, skills, resume
PlacementDrive  — drives linked to a Company; full lifecycle status (pending → approved / rejected / closed)
Application     — student–drive mapping; tracks status (applied → shortlisted → selected / rejected / waiting)
```

Relationships: `User ← Company → PlacementDrive → Application ← Student → User`

---

## ⚙️ Getting Started

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Clone the repo
git clone https://github.com/Debjeet-Dey/Placement_Portal_Application_1.git

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Open your browser at: **http://127.0.0.1:5000**

The SQLite database (`placementDatabase.db`) is created automatically in the `instance/` folder on first run. A default admin account is also seeded automatically — no manual setup needed.

---

## 🔑 Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | `admin@gmail.com` | `123` |

> Register a student or company account directly from the app to explore those flows. Company accounts require admin approval before login is permitted.

---

## 📁 Project Structure

```
Placement_Portal_Application_1/
├── app.py                          # Main Flask app — all routes and logic
├── models.py                       # SQLAlchemy models (User, Company, Student, PlacementDrive, Application)
├── requirements.txt
├── instance/
│   └── placementDatabase.db        # SQLite DB (auto-created on first run)
├── static/                         # Static assets (CSS, JS, images)
└── templates/
    ├── base.html                   # Shared layout — navbar, flash messages
    ├── landing_page.html           # Public landing page
    ├── auth/
    │   ├── login.html
    │   ├── student_register.html
    │   └── company_register.html
    ├── admin/
    │   ├── admin_dash.html
    │   ├── admin_edit_company.html
    │   ├── admin_edit_student.html
    │   ├── manage_companies.html
    │   ├── manage_students.html
    │   ├── manage_drives.html
    │   └── manage_applications.html
    ├── company/
    │   ├── company_dash.html
    │   ├── create_drive.html
    │   ├── company_edit_drive.html
    │   ├── comp_manage_drives.html
    │   └── comp_manage_applications.html
    └── student/
        ├── student_dash.html
        ├── student_profile.html
        └── application_history.html
```

---

## 📚 Course Context

- **Programme:** IIT Madras BS in Data Science and Applications
- **Course:** Modern Application Development I (MAD I)
- **Project:** Placement Portal Application V1

---

## 📄 License

This project was built for academic purposes. Feel free to use it as a reference.