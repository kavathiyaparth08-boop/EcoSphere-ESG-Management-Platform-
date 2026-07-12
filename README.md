# 🌍 EcoSphere — ESG Management Platform

A comprehensive Django-based **ESG (Environmental, Social, and Governance) Management Platform** that helps organizations track emissions, manage CSR activities, enforce governance policies, and gamify sustainable behavior across departments.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Django](https://img.shields.io/badge/Django-4.2-092E20?logo=django)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage](#-usage)
- [Screenshots](#-screenshots)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🔎 Overview

EcoSphere gives organizations a single dashboard to manage their entire ESG lifecycle — from logging carbon transactions and tracking emission goals, to running employee CSR challenges, enforcing governance policies, and generating board-ready ESG reports.

Each module (Environmental, Social, Governance, Gamification, Reports, Settings) is fully integrated with role-based navigation, live KPI tiles, and exportable reports.

---

## ✨ Features

### 🌱 Environmental
- Emission factor library (per source/unit)
- Product ESG profiles (carbon footprint, sustainability rating, recyclable/organic/fair-trade tags)
- Carbon transaction logging (manual entry & auto-generated from Purchase/Manufacturing/Fleet/Expenses)
- Environmental goals with target vs. current CO₂ progress tracking

### 👥 Social
- CSR activity management (Tree Plantation, Blood Donation, Beach Cleanup, ESG Workshops, etc.)
- Employee participation tracking with evidence upload
- Approval queue (Approve/Reject with proof review)
- Diversity dashboard

### 🛡️ Governance
- ESG policy management with versioning
- **Policy acknowledgements** — track which employees have acknowledged which policy, and when
- Audit management (auditor, findings, status)
- Compliance issue tracking (severity-tagged, resolution tracked)

### 🏆 Gamification
- Challenges with full lifecycle: Draft → Active → Under Review → Completed → Archived
- XP and points system
- Challenge participation tracking
- Badge gallery with auto-award on completion
- Rewards catalog with redemption
- Company-wide leaderboard

### 📊 Reports
- Environmental Report (emissions, goals, vendor & product breakdown)
- Social Report (diversity, CSR participation, training completion)
- Governance Report (policies, audits, compliance & risk summary)
- ESG Summary Report (executive overview — all 4 scores + department comparison)
- Custom Report Builder (filter by date range, department, module, employee, challenge, ESG category) with PDF/Excel/CSV export

### ⚙️ Settings
- Department management (with parent/child hierarchy)
- Category management
- ESG configuration (auto emission calculation, evidence requirements, auto-award badges, email alerts)
- Notification settings

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.8+, Django 4.2 |
| Frontend | Bootstrap 5, Bootstrap Icons, Chart.js |
| Forms | django-crispy-forms + crispy-bootstrap5 |
| Reports | ReportLab (PDF), openpyxl (Excel) |
| Images | Pillow |
| Database | SQLite (default, swappable for PostgreSQL/MySQL) |

---

## 📁 Project Structure

```
EcoSphere-ESG-Management-Platform/
├── ecosphere_project/        # Django project settings & root URLs
│   ├── settings.py
│   └── urls.py
├── esg/                       # Main ESG application
│   ├── models.py              # Data models (Department, Policy, Challenge, etc.)
│   ├── views.py                # Business logic & CRUD views
│   ├── forms.py                # ModelForms for all modules
│   ├── urls.py                  # App-level URL routing
│   ├── admin.py                  # Django admin configuration
│   ├── templates/esg/             # HTML templates (per module)
│   │   ├── environmental/
│   │   ├── social/
│   │   ├── governance/
│   │   ├── gamification/
│   │   ├── reports/
│   │   └── settings/
│   └── static/esg/                # CSS, JS, images
├── media/                       # User-uploaded files (evidence, avatars)
├── manage.py
└── requirements.txt
```

---

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/EcoSphere-ESG-Management-Platform.git
   cd EcoSphere-ESG-Management-Platform
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser** (for admin panel access)
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Open the app** at [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## 💡 Usage

- Register a new account, or log in with the superuser you created.
- Use the sidebar to navigate between **Environmental, Social, Governance, Gamification, Reports,** and **Settings**.
- Admin-level configuration (departments, categories, ESG weights) is available under **Settings**, or via Django admin at `/admin/`.

---

## 📸 Screenshots

> Add your own screenshots here, e.g.:
> ```markdown
> ![Dashboard](docs/screenshots/dashboard.png)
> ![Environmental Module](docs/screenshots/environmental.png)
> ```

---

## 🤝 Contributing

Contributions are welcome! Please open an issue first to discuss what you'd like to change, then submit a pull request.

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the `LICENSE` file for details.