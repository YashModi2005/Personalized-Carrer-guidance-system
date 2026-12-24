# Putting CareerPilot online

One server runs everything: the backend, the website and the database file.

## Before real students use it

- [ ] A career counselor or teacher has checked the careers, fees and pay in `backend/careers.py`.
- [ ] Your school or college has approved the privacy notice (`backend/privacy.py`) and the [parent consent form](PARENT_CONSENT_FORM.md).
- [ ] The hosting service can store student data under your rules. Ask where the data is kept.
- [ ] You have tried a restore (see Backups).
- [ ] You start with 10 to 20 students and a teacher present.

## What the host must offer

- Docker, or Python 3.10+ and Node.js 20.19+
- **A disk that survives restarts.** Many free plans erase files, which would delete every account.
- **HTTPS.** Without it, passwords can be read on the way. Most hosting services add it for you.
- **Exactly one running copy of the app.** The login limit and the database file need this.

## Settings

Set these on the host, not in a file in Git. The app does not start until the required ones are there.

| Setting | Required | Meaning |
| :--- | :--- | :--- |
| `ENV` | yes | `production` (already set in the Dockerfile) |
| `JWT_SECRET` | yes | At least 32 random characters. If you change it, everyone has to log in again. |
| `ADMIN_SECRET_KEY` | yes | At least 16 random characters. Every admin needs it to log in. Share it only with admins. |
| `DATA_DIR` | yes | Folder on the lasting disk (`/data` in the Dockerfile) |
| `ORG_NAME` | yes | School or college, shown in the privacy notice |
| `PRIVACY_CONTACT` | yes | Who to contact about data, shown in the privacy notice |
| `PORT` | no | Default 8000 |
| `BACKUP_DAYS` | no | How long backups are kept, default 14 |
| `FORWARDED_ALLOW_IPS` | see below | Address of the proxy in front of the app |

To make a random secret, run this once for each:

```
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**`FORWARDED_ALLOW_IPS`:** behind a proxy, which is how most hosts add HTTPS, the app sees the proxy's address for every visitor. After 100 wrong passwords in 15 minutes from all students together, nobody could log in for a while. Set this to the proxy's address. Use `*` only if nobody can reach the app except through the proxy.

## Start with Docker

```
docker build -t careerpilot .
docker run -d --name careerpilot --restart unless-stopped -p 127.0.0.1:8000:8000 -v careerpilot-data:/data --env-file production.env careerpilot
```

`production.env` holds the settings above, one `NAME=value` per line. Never add it to Git. This makes the app reachable only on the server itself, so put a proxy with HTTPS, such as Caddy or Nginx, in front of it.

## Start without Docker

```
cd frontend
npm ci
npm run build
cd ../backend
pip install -r requirements.txt
python main.py
```

Set the settings first. `http://your-server:8000/health` answers `{"status":"online"}` when the app and its database work.

## Everyday work for admins

Create your admin account on the website: choose **Create Account**, then **Admin**, and enter the admin key. In **Admin Panel > Students** you can:

- **Record parent consent** when you have the signed form. Students under 18 are blocked until then.
- **Remove consent** when a parent takes it back. Delete the account too if the parent asks for that.
- **Reset a password.** You get a temporary one to give the student in person.
- **Delete a student** and all their data.

After 5 wrong passwords, a student has to wait 15 minutes or ask for a reset.

## Backups

The app saves a checked copy of the database once a day in `DATA_DIR/backups` and removes copies after 14 days. **Admin Panel > Statistics** shows the time of the last one.

These copies are on the same disk, so they do not help if the disk fails. **Copy the newest file to another safe place regularly**, and delete those copies after 14 days too, because the privacy notice promises it. The files contain student data, so protect them.

Run these in `backend` with the same settings as the app:

```
python manage.py backup
python manage.py backups
python manage.py restore FILE
```

Stop the app before a restore. Accounts deleted after the backup stay deleted, as long as `deleted-accounts.txt` in `DATA_DIR` is still there, so copy that file along with the backups. Password resets and consents changed since the backup are undone, so check them afterwards.

An admin who forgot their password can be helped with `python manage.py reset-password USERNAME`.

## Known limits

- The app cannot check a student's age or a parent's signature. The school does that.
- MySQL was not tested on a real server, and its backups are not included. Use SQLite.
- The Dockerfile has not been built yet, because Docker was not available on the development computer.
