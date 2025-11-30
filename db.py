import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
from pathlib import Path
import getpass

# Load environment variables from .env
dotenv_path = Path(__file__).resolve().parent / '.env'
load_dotenv(dotenv_path)

# -------------------------------
# Helper functions
# -------------------------------
def _missing_env_vars():
    REQUIRED_ENV_VARS = ['DB_HOST', 'DB_PORT', 'DB_NAME', 'DB_USER', 'DB_PASSWORD']
    return [v for v in REQUIRED_ENV_VARS if not os.getenv(v)]

def _prompt_for_credentials():
    print("\n" + "="*50)
    print("  🔐 DATABASE CREDENTIALS")
    print("="*50)
    if not os.getenv('DB_HOST'):
        os.environ['DB_HOST'] = input("DB_HOST (default: localhost): ").strip() or 'localhost'
    if not os.getenv('DB_PORT'):
        os.environ['DB_PORT'] = input("DB_PORT (default: 5432): ").strip() or '5432'
    if not os.getenv('DB_NAME'):
        os.environ['DB_NAME'] = input("DB_NAME (default: shop_management): ").strip() or 'shop_management'
    if not os.getenv('DB_USER'):
        os.environ['DB_USER'] = input("DB_USER (default: shop_admin): ").strip() or 'shop_admin'
    if not os.getenv('DB_PASSWORD'):
        os.environ['DB_PASSWORD'] = getpass.getpass("DB_PASSWORD (hidden): ")
    print("="*50 + "\n")

# -------------------------------
# Database class
# -------------------------------
class Database:
    _connection_pool = None

    @classmethod
    def initialize(cls, prompt_if_missing=True):
        try:
            missing = _missing_env_vars()
            if missing and prompt_if_missing:
                _prompt_for_credentials()
                missing = _missing_env_vars()
            if missing:
                print("❌ Cannot initialize PostgreSQL: missing env vars:", missing)
                return False

            cls._connection_pool = psycopg2.pool.SimpleConnectionPool(
                1, 20,
                host=os.getenv('DB_HOST'),
                port=int(os.getenv('DB_PORT', 5432)),
                database=os.getenv('DB_NAME'),
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASSWORD'),
                connect_timeout=3
            )
            print("✅ Database connection pool created successfully (PostgreSQL)!")
            return True
        except Exception as e:
            print(f"❌ PostgreSQL connection failed: {e}")
            return False

    @classmethod
    def get_connection(cls):
        if cls._connection_pool:
            return cls._connection_pool.getconn()
        return None

    @classmethod
    def return_connection(cls, conn):
        if cls._connection_pool and conn:
            cls._connection_pool.putconn(conn)

    @classmethod
    def close_all_connections(cls):
        if cls._connection_pool:
            cls._connection_pool.closeall()
            print("✅ All database connections closed")

# -------------------------------
# Query executor
# -------------------------------
def execute_query(query, params=None, fetch=False, fetch_one=False):
    conn = None
    cursor = None
    try:
        conn = Database.get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        # SELECT queries
        if query.strip().upper().startswith('SELECT'):
            if fetch_one:
                return cursor.fetchone()
            if fetch:
                return cursor.fetchall()
            return None

        # INSERT ... RETURNING ...
        if 'RETURNING' in query.upper():
            result = cursor.fetchone()
            conn.commit()
            return result

        # UPDATE/DELETE/INSERT without RETURNING
        conn.commit()
        return cursor.rowcount

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Database error: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            Database.return_connection(conn)

# -------------------------------
# Table creation
# -------------------------------
def create_tables():
    tables = {
        'customers': """
            CREATE TABLE IF NOT EXISTS customers (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(20),
                email VARCHAR(100) UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """,
        'products': """
            CREATE TABLE IF NOT EXISTS products (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
                stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """,
        'sales': """
            CREATE TABLE IF NOT EXISTS sales (
                id SERIAL PRIMARY KEY,
                customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
                product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                total_price DECIMAL(10,2) NOT NULL,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
    }
    for name, query in tables.items():
        execute_query(query)
        print(f"✅ Table '{name}' created/verified")
