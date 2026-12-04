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
Requires Python 3.10+.
```bash
git clone https://github.com/Rithul-07/learnify.git
cd learnify
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env      # then edit the values
```

### 2. Database Setup (Optional - Demo Mode)
By default, if no database is connected, Learnify falls back to a **Demo Mode** using mock data so you can evaluate the UI without setup!

To use PostgreSQL locally:
1. Ensure PostgreSQL is installed and running.
2. Run the schema: `psql -U postgres -f postgres_schema.sql`
3. Set the `PG_*` variables in `.env`.

### 3. Run the App
```bash
set -a; source .env; set +a
flask --app "app:create_app()" run --debug
```
Open `http://127.0.0.1:5000`. A banner at the top shows when the app is in demo mode.

### 4. Run the Tests
```bash
pytest                 # demo-mode tests, no database needed
ruff check .
```
The PostgreSQL integration tests in `tests/test_postgres.py` run when `TEST_PG_HOST` is set. They create and drop a `learnify_test` database:
```bash
TEST_PG_HOST=localhost TEST_PG_USER=postgres TEST_PG_PASSWORD=secret pytest
```

### Configuration
| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs session cookies. If unset, a random key is used and logins reset on restart. |
| `ADMIN_SECRET_KEY` | Entering it on the register form creates an admin. Unset = admin sign-up disabled. |
| `PG_HOST`, `PG_PORT`, `PG_USER`, `PG_PASSWORD`, `PG_DB` | PostgreSQL connection. |
| `SESSION_COOKIE_SECURE` | Set to `1` behind HTTPS (set automatically on Render). |

### Security
- CSRF tokens on every form (Flask-WTF).
- Passwords hashed with Werkzeug; parameterised SQL everywhere.
- Database errors are logged server-side and never shown to users.

### Demo Credentials (demo mode only)
With no database and `DEMO_MODE=1`, any email/password logs you in as a student. Demo logins are always off when `DEMO_MODE` is unset. With PostgreSQL connected, register a normal account.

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
