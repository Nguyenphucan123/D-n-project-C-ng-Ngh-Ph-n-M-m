import sqlite3
import os
import sys
from config import load_config

# Import mysql-connector-python safely
try:
    import mysql.connector
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

class DatabaseManager:
    def __init__(self):
        self.config = load_config()
        self.db_type = self.config.get("db_type", "sqlite")
        self.connection = None

    def get_connection(self):
        """Creates and returns a raw connection based on db_type. Falls back to SQLite if MySQL fails."""
        self.config = load_config()
        self.db_type = self.config.get("db_type", "sqlite")
        
        if self.db_type == "mysql":
            if not MYSQL_AVAILABLE:
                print("MySQL connector not available. Falling back to SQLite.", file=sys.stderr)
                self.db_type = "sqlite"
                return self._get_sqlite_connection()
            try:
                mysql_cfg = self.config["mysql"]
                conn = mysql.connector.connect(
                    host=mysql_cfg["host"],
                    port=mysql_cfg["port"],
                    user=mysql_cfg["user"],
                    password=mysql_cfg["password"],
                    database=mysql_cfg["database"],
                    connect_timeout=3
                )
                return conn
            except Exception as e:
                print(f"Failed to connect to MySQL database: {e}. Falling back to SQLite.", file=sys.stderr)
                self.db_type = "sqlite"
                return self._get_sqlite_connection()
        else:
            return self._get_sqlite_connection()

    def _get_sqlite_connection(self):
        """Creates and returns an SQLite connection with Row factory enabled."""
        db_path = self.config.get("sqlite", {}).get("database_path", "contacts.db")
        # Ensure path is absolute relative to config.py
        if not os.path.isabs(db_path):
            db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), db_path)
        
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def format_query(self, query):
        """Replaces %s placeholders with ? if running SQLite."""
        if self.db_type == "sqlite":
            return query.replace("%s", "?")
        return query

    def initialize_database(self):
        """Initializes tables for MySQL or SQLite if they do not exist, and inserts default contact groups."""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            if self.db_type == "mysql":
                # MySQL Table Creation Queries
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    userId VARCHAR(10) PRIMARY KEY,
                    fullName VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    phone VARCHAR(20) UNIQUE NOT NULL,
                    passwordHash VARCHAR(64) NOT NULL,
                    role VARCHAR(20) NOT NULL DEFAULT 'Member'
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """)

                cursor.execute("""
                CREATE TABLE IF NOT EXISTS contactGroups (
                    groupId VARCHAR(8) PRIMARY KEY,
                    groupName VARCHAR(50) UNIQUE NOT NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """)

                cursor.execute("""
                CREATE TABLE IF NOT EXISTS contacts (
                    contactId VARCHAR(8) PRIMARY KEY,
                    userId VARCHAR(10) NOT NULL,
                    groupId VARCHAR(8) NULL,
                    fullName VARCHAR(100) NOT NULL,
                    primaryPhone VARCHAR(20) NOT NULL,
                    email VARCHAR(100) NULL,
                    address TEXT NULL,
                    notes TEXT NULL,
                    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (userId) REFERENCES users(userId) ON DELETE CASCADE,
                    FOREIGN KEY (groupId) REFERENCES contactGroups(groupId) ON DELETE SET NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """)

                cursor.execute("""
                CREATE TABLE IF NOT EXISTS systemlogs (
                    logId VARCHAR(8) PRIMARY KEY,
                    actor_userId VARCHAR(10) NULL,
                    actionType VARCHAR(50) NOT NULL,
                    actionDetail TEXT NOT NULL,
                    targetId VARCHAR(10) NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (actor_userId) REFERENCES users(userId) ON DELETE SET NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """)
            else:
                # SQLite Table Creation Queries
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    userId TEXT PRIMARY KEY,
                    fullName TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT UNIQUE NOT NULL,
                    passwordHash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'Member'
                );
                """)

                cursor.execute("""
                CREATE TABLE IF NOT EXISTS contactGroups (
                    groupId TEXT PRIMARY KEY,
                    groupName TEXT UNIQUE NOT NULL
                );
                """)

                cursor.execute("""
                CREATE TABLE IF NOT EXISTS contacts (
                    contactId TEXT PRIMARY KEY,
                    userId TEXT NOT NULL,
                    groupId TEXT NULL,
                    fullName TEXT NOT NULL,
                    primaryPhone TEXT NOT NULL,
                    email TEXT NULL,
                    address TEXT NULL,
                    notes TEXT NULL,
                    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (userId) REFERENCES users(userId) ON DELETE CASCADE,
                    FOREIGN KEY (groupId) REFERENCES contactGroups(groupId) ON DELETE SET NULL
                );
                """)

                cursor.execute("""
                CREATE TABLE IF NOT EXISTS systemlogs (
                    logId TEXT PRIMARY KEY,
                    actor_userId TEXT NULL,
                    actionType TEXT NOT NULL,
                    actionDetail TEXT NOT NULL,
                    targetId TEXT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (actor_userId) REFERENCES users(userId) ON DELETE SET NULL
                );
                """)

            def get_next_group_id():
                if self.db_type == "mysql":
                    cursor.execute("SELECT groupId FROM contactGroups WHERE groupId LIKE 'GRP%' ORDER BY groupId DESC LIMIT 1")
                else:
                    cursor.execute("SELECT groupId FROM contactGroups WHERE groupId LIKE 'GRP%' ORDER BY groupId DESC LIMIT 1")
                row = cursor.fetchone()
                if row:
                    try:
                        val = row["groupId"]
                    except Exception:
                        try:
                            val = row[0]
                        except Exception:
                            val = str(row)
                    suffix = val[3:] if isinstance(val, str) else ""
                    if suffix.isdigit():
                        next_num = int(suffix) + 1
                    else:
                        next_num = 1
                else:
                    next_num = 1
                return f"GRP{str(next_num).zfill(5)}"

            # Seed default contact groups: Family, Work, Friends
            groups = ["Family", "Work", "Friends"]
            for group in groups:
                if self.db_type == "mysql":
                    cursor.execute("SELECT groupId FROM contactGroups WHERE groupName = %s", (group,))
                else:
                    cursor.execute("SELECT groupId FROM contactGroups WHERE groupName = ?", (group,))
                if not cursor.fetchone():
                    new_gid = get_next_group_id()
                    if self.db_type == "mysql":
                        cursor.execute("INSERT INTO contactGroups (groupId, groupName) VALUES (%s, %s)", (new_gid, group))
                    else:
                        cursor.execute("INSERT INTO contactGroups (groupId, groupName) VALUES (?, ?)", (new_gid, group))

            conn.commit()
        except Exception as e:
            print(f"Error initializing database: {e}", file=sys.stderr)
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

    def execute_query(self, query, params=None):
        """Executes an INSERT, UPDATE, or DELETE query."""
        conn = self.get_connection()
        cursor = conn.cursor()
        query = self.format_query(query)
        try:
            cursor.execute(query, params or ())
            conn.commit()
            last_id = cursor.lastrowid
            return last_id
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def fetch_all(self, query, params=None):
        """Fetches all rows for a SELECT query, returning a list of dictionaries."""
        conn = self.get_connection()
        query = self.format_query(query)
        
        # MySQL dictionary cursor vs SQLite Row factory
        if self.db_type == "mysql":
            cursor = conn.cursor(dictionary=True)
        else:
            cursor = conn.cursor()

        try:
            cursor.execute(query, params or ())
            rows = cursor.fetchall()
            
            if self.db_type == "sqlite":
                # Convert sqlite3.Row to standard dictionaries
                return [dict(row) for row in rows]
            return rows
        finally:
            cursor.close()
            conn.close()

    def fetch_one(self, query, params=None):
        """Fetches a single row for a SELECT query, returning a dictionary or None."""
        conn = self.get_connection()
        query = self.format_query(query)
        
        # MySQL dictionary cursor vs SQLite Row factory
        if self.db_type == "mysql":
            cursor = conn.cursor(dictionary=True)
        else:
            cursor = conn.cursor()

        try:
            cursor.execute(query, params or ())
            row = cursor.fetchone()
            
            if row is None:
                return None
            if self.db_type == "sqlite":
                return dict(row)
            return row
        finally:
            cursor.close()
            conn.close()
