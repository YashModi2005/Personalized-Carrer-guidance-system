# CareerPilot

A web app that suggests careers to students. You type your interests, skills and activities, and it shows careers that fit your answers, explains why, and lists what to learn next.

## Features

- **Career matches:** up to six careers, each labelled Strong, Good or Possible.
- **Reasons:** every match shows which of your answers it is based on.
- **Skills and roadmap:** the skills you already listed, the ones to learn, and steps to take.
- **Career coach:** a chat that answers a fixed set of questions about your results (roadmap, missing skills, salary, interviews, mock interview and more).
- **History and admin panel:** students see their past results; admins see all assessments and simple statistics.

## How matching works

There is no trained AI model. The app compares the words you type with 72 hand-written career descriptions, using TF-IDF text similarity from scikit-learn.

- Careers are ordered by similarity. Interests and technical skills count double.
- **Strong** means at least three of your answers match the career, **Good** at least two, **Possible** fewer. A career never gets a stronger label than one ranked above it.
- The same answers always give the same result. Your name and academic score do not change it.

On 20 sample student profiles that were written after the matcher was finished, a suitable career came first 17 times and was in the top three 19 times. The profiles are in [`backend/tests/profiles.py`](backend/tests/profiles.py). They were written by hand for testing, so this is a check of the code, not proof of how well it works for real students.

### Limits

- It knows only 72 careers. For example, it has no journalist, hotel manager or interior designer.
- It understands English only.
- Salaries, growth and employers are rough US examples without a checked source.
- The coach follows rules. It does not understand free conversation and cannot grade interview answers.

Use the results as a starting point, and talk to a teacher or counselor before you decide.

## Setup

You need [Python 3.10+](https://www.python.org/downloads/) and [Node.js 20.19+](https://nodejs.org/). You do not need MySQL or Git LFS.

**1. Backend** (first terminal)

```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python create_demo_users.py
python main.py
```

On Mac or Linux, use `source venv/bin/activate` for the third line.

`create_demo_users.py` prints a student login, an admin login and the admin secret key. Run it again to get new passwords. You can also create your own student account on the website.

**2. Website** (second terminal)

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Settings

The first start creates `backend/.env` with random secrets. It is ignored by Git, so do not share it. All settings are listed in [`backend/.env.example`](backend/.env.example).

Data is stored in `backend/career_guidance.sqlite3`. To use MySQL instead, see [MYSQL_HELP.md](MYSQL_HELP.md). If the backend runs on another address, set `VITE_API_URL` in `frontend/.env`.

## Tests

```
cd backend
pip install -r requirements-dev.txt
python -m pytest
```

For the website, run `npm run lint` and `npm run build` in `frontend`.

## Project layout

| Path | What it does |
| :--- | :--- |
| `backend/main.py` | API |
| `backend/matcher.py` | Career matching and missing skills |
| `backend/career_data.py` | The 72 careers and their keywords |
| `backend/agent.py` | Career coach |
| `backend/database_sqlite.py`, `backend/database_mysql.py` | Storage |
| `frontend/src/components/` | The screens |

## Author

**Yash Modi**, final year project
