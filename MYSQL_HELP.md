# Using MySQL (optional)

The app uses SQLite by default and needs no database setup. Follow these steps only if you want MySQL.

1. Start your MySQL server. On Windows, open **Services**, find **MySQL80** (or similar) and click **Start**.
2. In `backend`, run `pip install mysql-connector-python`.
3. Add these lines to `backend/.env`, with your own password:

   ```
   DB_ENGINE=mysql
   MYSQL_HOST=localhost
   MYSQL_USER=root
   MYSQL_PASSWORD=your_password
   MYSQL_DATABASE=career_pilot_db
   ```

4. Start the backend. It creates the database and tables by itself.

Accounts and history are not copied between SQLite and MySQL.

MySQL has not been tested on a real server, and the daily backups work only with SQLite. For real students, use SQLite.
