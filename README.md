# 🎓 Learnify

A full-stack, scalable online learning platform designed with a modern glassmorphism UI. Built with **Flask, PostgreSQL**, and a custom-tailored design system.

---

## ✨ Features

- **Robust Authentication:** Secure session-based user and admin login.
- **Dynamic Content:** Browse, search, and filter courses by category and difficulty.
- **Interactive Syllabus:** Accordion-style lesson progression and real-time tracking.
- **Admin Dashboard:** Role-based access control for creating courses, managing students, and viewing platform statistics.
- **Automated Certification:** Earn dynamically generated certificates upon course completion.

---

## 🛠️ Architecture & Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | HTML5, Vanilla CSS, JS (Custom Glassmorphism) |
| **Backend** | Python Flask (Blueprints, Application Factory) |
| **Database** | PostgreSQL (`psycopg2`, `RealDictCursor`) |
| **Templating** | Jinja2 |
| **Deployment** | Gunicorn (Prepared for Render / Vercel) |

---

## 🚀 Deployment (1-Click Setup)

This project is configured to run effortlessly on **Render**. 

1. Connect your GitHub repository to Render.
2. The `render.yaml` blueprint will automatically provision a **Web Service** and a **PostgreSQL Database**.
3. All environment variables (`PG_HOST`, `PG_USER`, etc.) are automatically injected!

---

## 💻 Local Development

### 1. Clone & Setup
```bash
git clone https://github.com/your-username/learnify.git
cd learnify
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Database Setup (Optional - Demo Mode)
By default, if no database is connected, Learnify falls back to a **Demo Mode** using mock data so you can evaluate the UI without setup!

To use PostgreSQL locally:
1. Ensure PostgreSQL is installed and running.
2. Run the schema: `psql -U postgres -f postgres_schema.sql`
3. Set environment variables (`PG_HOST`, `PG_USER`, `PG_PASSWORD`, `PG_DB`).

### 3. Run the App
```bash
flask run --debug
```
Open `http://127.0.0.1:5000`

### Demo Credentials
| Role | Email | Password |
|---|---|---|
| **Admin** | `admin@learnify.com` | `admin123` |
| **Student**| Any email | Any password |

---

## 🎨 Design System

- **Typography:** `Outfit` from Google Fonts.
- **Aesthetics:** True glassmorphism using `backdrop-filter: blur(20px)` and semi-transparent borders.
- **Dynamic Backgrounds:** Animated gradient blobs that float to create depth.
- **Zero Frameworks:** No Bootstrap styling—pure, custom CSS for a distinct look.

---

## 📄 License
MIT License. Built with 💜 for learners everywhere.
