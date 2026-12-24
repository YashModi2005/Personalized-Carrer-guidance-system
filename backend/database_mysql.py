"""Optional MySQL storage, used only when DB_ENGINE=mysql is set in backend/.env.

Needs a running MySQL server and `pip install mysql-connector-python`.
"""
import os
import secrets

import mysql.connector

import config  # noqa: F401  (loads backend/.env)

# MySQL Configuration
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'career_pilot_db')
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def init_db():
    # Base initialization connection
    conn_config = {
        'host': DB_CONFIG['host'],
        'user': DB_CONFIG['user'],
        'password': DB_CONFIG['password'],
        'auth_plugin': 'mysql_native_password' # Ensure compatibility with various MySQL versions
    }
    conn = mysql.connector.connect(**conn_config)
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
    conn.close()

    # Connect to the target database
    conn = get_connection()
    cursor = conn.cursor()
    
    # Career Recommendations Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recommendations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            name VARCHAR(255) NOT NULL,
            academic_percentage FLOAT,
            interests TEXT,
            tech_skills TEXT,
            soft_skills TEXT,
            extracurriculars TEXT,
            predicted_career VARCHAR(255),
            match_score FLOAT,
            match_level VARCHAR(20),
            full_json LONGTEXT,
            profile_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Chats history table with Full-Text Search and Soft Delete support
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chats (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            session_id VARCHAR(255),
            message TEXT NOT NULL,
            response TEXT NOT NULL,
            is_deleted BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FULLTEXT(message, response)
        ) ENGINE=InnoDB
    ''')

    # System Auditing Logs Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            event_type VARCHAR(100) NOT NULL,
            event_description TEXT,
            user_id INT,
            ip_address VARCHAR(45),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Migration: Add session_id if it doesn't exist
    try:
        cursor.execute("ALTER TABLE chats ADD COLUMN session_id VARCHAR(255) AFTER user_id")
    except mysql.connector.Error:
        pass # Already exists
    
    # System Metrics
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metrics (
            id INT AUTO_INCREMENT PRIMARY KEY,
            metric_name VARCHAR(255) NOT NULL,
            metric_value FLOAT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) UNIQUE NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            role ENUM('student', 'counselor') NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 1. SOFT DELETE MIGRATION: Add is_deleted to recommendations
    try:
        cursor.execute("ALTER TABLE recommendations ADD COLUMN is_deleted BOOLEAN DEFAULT FALSE")
    except mysql.connector.Error:
        pass

    # Databases made by earlier versions of the app do not have these columns yet
    for column in ("match_level VARCHAR(20)", "profile_json TEXT"):
        try:
            cursor.execute(f"ALTER TABLE recommendations ADD COLUMN {column}")
        except mysql.connector.Error:
            pass  # Already exists

    for column in ("token_version INT NOT NULL DEFAULT 0", "must_change_password BOOLEAN NOT NULL DEFAULT FALSE", "age_group VARCHAR(10)",
                   "notice_version VARCHAR(20)", "notice_at TIMESTAMP NULL", "parent_consent_at TIMESTAMP NULL", "parent_consent_by VARCHAR(255)"):
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {column}")
        except mysql.connector.Error:
            pass  # Already exists

    # 2. ANALYTICAL VIEW: Student Progress Summary
    cursor.execute("DROP VIEW IF EXISTS student_progress_view")
    cursor.execute('''
        CREATE VIEW student_progress_view AS
        SELECT 
            u.id as user_id,
            u.username,
            COUNT(r.id) as assessment_count,
            MAX(r.match_score) as highest_match_score,
            AVG(r.match_score) as avg_match_score,
            MAX(r.created_at) as last_assessment_date
        FROM users u
        LEFT JOIN recommendations r ON u.id = r.user_id
        WHERE r.is_deleted = FALSE OR r.is_deleted IS NULL
        GROUP BY u.id, u.username
    ''')

    # 3. STORED PROCEDURE: Get Detailed Career Profile
    cursor.execute("DROP PROCEDURE IF EXISTS GetCareerProfile")
    cursor.execute('''
        CREATE PROCEDURE GetCareerProfile(IN p_user_id INT)
        BEGIN
            SELECT * FROM recommendations 
            WHERE user_id = p_user_id AND is_deleted = FALSE 
            ORDER BY created_at DESC;
        END
    ''')

    # 4. TRIGGER: Auto-Welcome Chat on Registration
    # Note: Delimiters are handled by mysql-connector internally if sent as one block or properly handled
    cursor.execute("DROP TRIGGER IF EXISTS after_user_registration")
    cursor.execute('''
        CREATE TRIGGER after_user_registration
        AFTER INSERT ON users
        FOR EACH ROW
        BEGIN
            INSERT INTO chats (user_id, session_id, message, response)
            VALUES (NEW.id, 'SYSTEM_INIT', 'User Registered', 'Welcome to CareerPilot! Take the assessment to see careers that suit you.');
        END
    ''')
    
    conn.commit()
    conn.close()
    print(f"MySQL Database '{DB_CONFIG['database']}' initialized.")

def save_recommendation(user_id, name, marks, career, score, level, full_json, profile_json):
    """Returns the id of the new row."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO recommendations
        (user_id, name, academic_percentage, predicted_career, match_score, match_level, full_json, profile_json)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ''', (user_id, name, marks, career, score, level, full_json, profile_json))
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id

def update_recommendation(row_id, user_id, career, score, level, full_json, profile_json):
    """Replaces one of the student's own results. False if it does not exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM recommendations WHERE id = %s AND user_id = %s', (row_id, user_id))
    found = cursor.fetchone() is not None
    if found:
        cursor.execute('''
            UPDATE recommendations SET predicted_career = %s, match_score = %s, match_level = %s, full_json = %s, profile_json = %s
            WHERE id = %s AND user_id = %s
        ''', (career, score, level, full_json, profile_json, row_id, user_id))
        conn.commit()
    conn.close()
    return found

def get_user_recommendations(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM recommendations WHERE user_id = %s ORDER BY created_at DESC', (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def save_chat(user_id, message, response, session_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    # Log the event (Auditing)
    cursor.execute('''
        INSERT INTO system_logs (event_type, event_description, user_id)
        VALUES (%s, %s, %s)
    ''', ('CHAT_MESSAGE', f'User sent: {message[:50]}...', user_id))
    
    cursor.execute('''
        INSERT INTO chats (user_id, session_id, message, response)
        VALUES (%s, %s, %s, %s)
    ''', (user_id, session_id, message, response))
    conn.commit()
    conn.close()

def search_chats(user_id, query):
    """5. FULL-TEXT SEARCH Implementation"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT *, MATCH(message, response) AGAINST(%s IN NATURAL LANGUAGE MODE) as score
        FROM chats 
        WHERE user_id = %s AND is_deleted = FALSE
        AND MATCH(message, response) AGAINST(%s IN NATURAL LANGUAGE MODE)
        ORDER BY score DESC
    ''', (query, user_id, query))
    rows = cursor.fetchall()
    conn.close()
    return rows

def soft_delete_chat(chat_id):
    """6. SOFT DELETE Implementation"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE chats SET is_deleted = TRUE WHERE id = %s', (chat_id,))
    conn.commit()
    conn.close()

def get_user_chats(user_id, limit=5, session_id=None):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    if session_id:
        cursor.execute('SELECT * FROM chats WHERE user_id = %s AND session_id = %s AND is_deleted = FALSE ORDER BY created_at DESC LIMIT %s', (user_id, session_id, limit))
    else:
        cursor.execute('SELECT * FROM chats WHERE user_id = %s AND is_deleted = FALSE ORDER BY created_at DESC LIMIT %s', (user_id, limit))
    rows = cursor.fetchall()
    conn.close()
    # Return in chronological order for the agent to build context
    return rows[::-1]

def get_latest_recommendation(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM recommendations WHERE user_id = %s ORDER BY created_at DESC LIMIT 1', (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row

def get_all_recommendations():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    # Get all recommendations with a count of total assessments for that voyager
    # We use a subquery to pre-calculate counts to ensure performance
    query = '''
        SELECT r.*, counts.total as assessment_count
        FROM recommendations r
        LEFT JOIN (
            SELECT 
                name, user_id, 
                COUNT(*) as total
            FROM recommendations
            GROUP BY name, user_id
        ) counts ON r.name = counts.name AND (r.user_id = counts.user_id OR (r.user_id IS NULL AND counts.user_id IS NULL))
        ORDER BY r.created_at DESC
    '''
    cursor.execute(query)
    rows = cursor.fetchall()
    
    conn.close()
    return rows

def get_stats():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute('SELECT COUNT(DISTINCT user_id) as total_users FROM recommendations WHERE is_deleted = FALSE')
    total_users = cursor.fetchone()['total_users']

    cursor.execute('SELECT COUNT(*) as total_sessions FROM recommendations WHERE is_deleted = FALSE')
    total_sessions = cursor.fetchone()['total_sessions']
    
    cursor.execute('SELECT predicted_career, COUNT(*) as count FROM recommendations WHERE is_deleted = FALSE GROUP BY predicted_career ORDER BY count DESC')
    top_careers = [{"career": row['predicted_career'], "count": row['count']} for row in cursor.fetchall()]
    
    cursor.execute('SELECT match_level, COUNT(*) as count FROM recommendations WHERE is_deleted = FALSE AND match_level IS NOT NULL GROUP BY match_level')
    levels = {row['match_level']: row['count'] for row in cursor.fetchall()}

    conn.close()
    return {
        "total_sessions": total_sessions,
        "total_users": total_users,
        "match_levels": levels,
        "top_career_trends": top_careers,
    }

def create_user(username, hashed_password, role):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO users (username, hashed_password, role)
            VALUES (%s, %s, %s)
        ''', (username, hashed_password, role))
        conn.commit()
        return True
    except mysql.connector.IntegrityError:
        return False  # username already taken
    finally:
        conn.close()

def get_user_by_username(username):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
    row = cursor.fetchone()
    conn.close()
    return row


def _write(*statements):
    """Runs (query, values) pairs as one change."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        for query, values in statements:
            cursor.execute(query, values)
        conn.commit()
    finally:
        conn.close()


def _read(query, values=()):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, values)
        return cursor.fetchall()
    finally:
        conn.close()


def set_password(username, hashed_password, must_change=False):
    """Also ends every login made with the old password."""
    _write(('UPDATE users SET hashed_password = %s, must_change_password = %s, token_version = %s WHERE username = %s',
            (hashed_password, int(must_change), secrets.randbelow(2**31), username)))


def get_user(user_id):
    rows = _read('SELECT * FROM users WHERE id = %s', (user_id,))
    return rows[0] if rows else None


def get_students():
    return _read('''
        SELECT u.*, (SELECT COUNT(*) FROM recommendations r WHERE r.user_id = u.id) AS assessments,
               (SELECT r.name FROM recommendations r WHERE r.user_id = u.id ORDER BY r.id DESC LIMIT 1) AS name
        FROM users u WHERE u.role = 'student' ORDER BY u.id DESC
    ''')


def accept_notice(user_id, version, age_group):
    """A parent's consent was for the text they saw, so a new version needs a new one."""
    _write(('''UPDATE users SET notice_version = %s, notice_at = CURRENT_TIMESTAMP, age_group = %s,
               parent_consent_at = NULL, parent_consent_by = NULL WHERE id = %s''', (version, age_group, user_id)))


def set_parent_consent(user_id, recorded_by):
    """recorded_by is the admin's username, or None to take the consent back."""
    _write(('''UPDATE users SET parent_consent_by = %s,
               parent_consent_at = CASE WHEN %s IS NULL THEN NULL ELSE CURRENT_TIMESTAMP END WHERE id = %s''',
            (recorded_by, recorded_by, user_id)))


def delete_user(user_id):
    """Removes the account and everything in it. system_logs also holds parts of chat messages."""
    _write(*((f'DELETE FROM {table} WHERE {column} = %s', (user_id,))
             for table, column in (('chats', 'user_id'), ('system_logs', 'user_id'), ('recommendations', 'user_id'), ('users', 'id'))))
