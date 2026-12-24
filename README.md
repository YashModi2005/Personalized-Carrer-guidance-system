# CareerPilot

A career guidance web app for students in India, from Class 8 to after college. You answer questions about what you enjoy, what you are good at and what matters to you. It suggests six careers, explains why each one fits, and shows how to get there from the class you are in now.

## Features

- **Assessment (about five minutes):** a 24-question interest quiz, eight strengths, your goals, and your class, subjects, marks, budget and study time.
- **Six careers, with reasons:** each one shows what fits you and what speaks against it, such as fees above your budget.
- **Closed routes are shown honestly:** if a career suits you but needs subjects you did not take, the app says so and names an open second option.
- **A plan for each career:** steps for this week, this month and the years ahead, with links to official exam sites.
- **Class 11 subject advice** for students in Class 8 to 10.
- **"Not for me":** remove a career and the list changes. You can also compare careers side by side and print your plan.
- **Career coach:** a chat that answers common questions about exams, fees, parents, second options and more, using your own results.
- **History and admin panel:** students can reopen past results. Admins see all assessments and simple statistics.
- **Safety for real students:** a privacy notice, parent consent for under-18s, a login limit, password reset by an admin, account deletion and daily backups.

## How matching works

There is no trained AI model. The rules are in [`backend/guidance.py`](backend/guidance.py):

1. The quiz measures six interest types (Holland's RIASEC model: Doer, Thinker, Creator, Helper, Leader, Organiser).
2. Each of the 83 careers gets a score: 50% interests, 30% strengths, 20% goals. Things you type under "Anything else you like" add a little.
3. The score drops if the course is longer than you want to study or costs more than your budget.
4. Your class, subjects or degree decide whether the way in is open.
5. **Strong**, **Good** and **Possible** describe how well a career fits your answers. They do not predict success.

The same answers always give the same result.

### How it was checked

30 sample students are in [`backend/tests/students.py`](backend/tests/students.py). The rules were adjusted on 16 of them. On the other 14, run after the rules were finished, a suitable career came first every time. One admission rule (nursing) was corrected afterwards, and the result stayed the same. The same author wrote the students, the expected careers and the rules, so this checks the logic. It does not prove how well the app works for real students.

### Limits

- **Pay and fees are rough guesses** without an official source.
- **Exam and admission rules change every year.** The main ones were checked in December 2026. Always check the official site.
- The interest quiz was written for this app and has not been scientifically validated.
- It works in English only.
- The coach follows rules. It does not understand free conversation.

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

Open http://localhost:5180.

## Settings

The first start creates `backend/.env` with random secrets. It is ignored by Git, so do not share it. All settings are listed in [`backend/.env.example`](backend/.env.example).

Data is stored in `backend/career_guidance.sqlite3`. To use MySQL instead, see [MYSQL_HELP.md](MYSQL_HELP.md). If the backend runs on another address, set `VITE_API_URL` in `frontend/.env`.

## Putting it online

See [DEPLOY.md](DEPLOY.md). It lists what to do before real students use the app. A draft [parent consent form](PARENT_CONSENT_FORM.md) is included, and your school or college has to approve it.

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
| `backend/guidance.py` | Scoring, route checks and plans |
| `backend/careers.py` | The 83 careers, with routes, exams and links |
| `backend/assessment.py` | The questions |
| `backend/text_match.py` | Matching typed words |
| `backend/accounts.py`, `backend/auth.py` | Sign-up, login, consent, password reset, deletion |
| `backend/limiter.py` | Login limit |
| `backend/privacy.py` | The privacy notice |
| `backend/backup.py`, `backend/manage.py` | Backups and server commands |
| `backend/agent.py` | Career coach |
| `backend/database_sqlite.py`, `backend/database_mysql.py` | Storage |
| `frontend/src/components/` | The screens |

## Author

**Yash Modi**, final year project
