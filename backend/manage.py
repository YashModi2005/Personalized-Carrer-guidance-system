"""Tasks for the person who runs the server.

python manage.py backup                      make a backup now
python manage.py backups                     list the backups
python manage.py restore FILE                put a backup back (stop the server first)
python manage.py reset-password USERNAME     new temporary password, also for admins
python manage.py delete-user USERNAME        delete an account and all its data, also for admins
"""
import sys
from pathlib import Path

import auth
import backup
import database


def find(username):
    user = database.get_user_by_username(username)
    if not user:
        sys.exit(f"No account is called {username!r}")
    return user


def main(args):
    if args == ["backup"]:
        print("Saved", backup.make_backup())
    elif args == ["backups"]:
        print("\n".join(str(p) for p in backup.backups()) or "No backups yet")
    elif len(args) == 2 and args[0] == "restore":
        if not Path(args[1]).is_file():
            sys.exit(f"No such file: {args[1]}")
        print("The server must be stopped. This replaces all current data with the backup.")
        if input("Type RESTORE to continue: ") != "RESTORE":
            sys.exit("Nothing was changed")
        print("Restored. The data from before is saved in", backup.restore(Path(args[1])))
        print("Everyone has to log in again. Password resets and parent consents changed since that backup are undone, so check them.")
    elif len(args) == 2 and args[0] == "reset-password":
        user, password = find(args[1]), auth.temporary_password()
        database.set_password(user["username"], auth.get_password_hash(password), must_change=True)
        print(f"Temporary password for {user['username']}: {password}")
    elif len(args) == 2 and args[0] == "delete-user":
        user = find(args[1])
        if input(f"This deletes {user['username']} and all their data. Type the username to continue: ") != user["username"]:
            sys.exit("Nothing was changed")
        database.delete_user(user["id"])
        print("Deleted")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    database.init_db()
    main(sys.argv[1:])
