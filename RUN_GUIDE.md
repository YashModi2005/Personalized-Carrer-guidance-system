# How to run CareerPilot

The first-time setup is in [README.md](README.md#setup). After that:

1. Start the backend: double-click `start_backend.bat`, or run `python main.py` in `backend` with the virtual environment active. Keep the window open.
2. Start the website: double-click `start_frontend.bat`, or run `npm run dev` in `frontend`.
3. Open http://localhost:5173.

## If something goes wrong

- **"Cannot reach the server":** the backend is not running. Start it first.
- **`python` not found:** reinstall Python and tick "Add Python to PATH".
- **"Too many wrong attempts":** wait 15 minutes, or ask an admin to reset the password in **Admin Panel > Students**.
- **"Waiting for your parent or guardian":** an admin records the consent in **Admin Panel > Students**.
- **Forgot the demo passwords:** run `python create_demo_users.py` in `backend` again. It makes new ones.
- **Admin secret key:** it is `ADMIN_SECRET_KEY` in `backend/.env`.
- **"This result is from the old version":** results saved before the new assessment cannot show a plan. Take the assessment again.
