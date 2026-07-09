"""
用户系统: 注册→送¥10→自建API Key→消费跟踪
"""
import sqlite3, secrets, hashlib, time
from datetime import datetime
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path("data/users.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

@contextmanager
def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_db() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                balance REAL DEFAULT 10.0,
                total_used REAL DEFAULT 0,
                created_at TEXT,
                last_login TEXT
            );
            CREATE TABLE IF NOT EXISTS api_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                api_key TEXT UNIQUE NOT NULL,
                key_hash TEXT UNIQUE NOT NULL,
                name TEXT DEFAULT 'default',
                enabled INTEGER DEFAULT 1,
                created_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS usage_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key_hash TEXT NOT NULL,
                model TEXT,
                tokens_in INTEGER DEFAULT 0,
                tokens_out INTEGER DEFAULT 0,
                cost REAL DEFAULT 0,
                created_at TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_usage_key ON usage_log(key_hash, created_at);
        """)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register(email, password):
    """注册新用户 → 送¥10"""
    pwd_hash = hash_password(password)
    now = datetime.utcnow().isoformat()
    with get_db() as db:
        try:
            db.execute(
                "INSERT INTO users (email, password_hash, balance, created_at) VALUES (?, ?, 10.0, ?)",
                (email, pwd_hash, now)
            )
            return {"success": True, "message": "注册成功,已赠送 ¥10.00"}
        except sqlite3.IntegrityError:
            return {"success": False, "message": "该邮箱已注册"}

def login(email, password):
    """登录, 返回用户信息和余额"""
    pwd_hash = hash_password(password)
    with get_db() as db:
        row = db.execute(
            "SELECT * FROM users WHERE email=? AND password_hash=?",
            (email, pwd_hash)
        ).fetchone()
        if row:
            db.execute("UPDATE users SET last_login=? WHERE id=?", (datetime.utcnow().isoformat(), row["id"]))
        return dict(row) if row else None

def create_key(user_id, name="default"):
    """用户自己创建 API Key"""
    api_key = f"sk-{secrets.token_hex(20)}"
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()[:16]
    with get_db() as db:
        db.execute(
            "INSERT INTO api_keys (user_id, api_key, key_hash, name, created_at) VALUES (?,?,?,?,?)",
            (user_id, api_key, key_hash, name, datetime.utcnow().isoformat())
        )
    return api_key

def get_user_keys(user_id):
    """获取用户的所有 API Key"""
    with get_db() as db:
        rows = db.execute(
            "SELECT id, api_key, name, enabled, created_at FROM api_keys WHERE user_id=?",
            (user_id,)
        ).fetchall()
    return [dict(r) for r in rows]

def delete_key(user_id, key_id):
    with get_db() as db:
        db.execute("DELETE FROM api_keys WHERE id=? AND user_id=?", (key_id, user_id))

def get_balance(user_id):
    with get_db() as db:
        row = db.execute("SELECT balance FROM users WHERE id=?", (user_id,)).fetchone()
    return row["balance"] if row else 0

def get_usage(user_id, days=7):
    """获取最近 N 天的使用统计"""
    with get_db() as db:
        # 获取用户的所有 key_hashes
        keys = db.execute("SELECT key_hash FROM api_keys WHERE user_id=?", (user_id,)).fetchall()
        key_hashes = [k["key_hash"] for k in keys]
        if not key_hashes:
            return {"total_cost": 0, "total_requests": 0}

        since = (datetime.utcnow()).strftime("%Y-%m-%d") if days == 1 else None
        if not since:
            return {"total_cost": 0, "total_requests": 0}

        rows = db.execute(
            "SELECT COUNT(*) as cnt, SUM(cost) as total FROM usage_log WHERE key_hash IN ({}) AND created_at>=?".format(
                ",".join("?" * len(key_hashes))
            ), tuple(key_hashes + [since])
        ).fetchone()
    return {"total_cost": rows["total"] or 0, "total_requests": rows["cnt"] or 0}

init_db()
print("[UserSystem] 用户系统就绪 (注册送¥10)")
