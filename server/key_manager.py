"""
免费 API Key 管理系统
功能: 注册 → 领取免费Key → 限流控制 → 过期清理
"""
import os, sqlite3, secrets, hashlib, time
from datetime import datetime, timedelta
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(os.environ.get("FREEKEY_DB", "data/freekeys.db"))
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
            CREATE TABLE IF NOT EXISTS free_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                api_key TEXT UNIQUE NOT NULL,
                key_hash TEXT UNIQUE NOT NULL,
                user_email TEXT,
                tier TEXT DEFAULT 'free',
                daily_limit INTEGER DEFAULT 50,
                requests_today INTEGER DEFAULT 0,
                last_reset_date TEXT,
                total_requests INTEGER DEFAULT 0,
                created_at TEXT,
                expires_at TEXT,
                enabled INTEGER DEFAULT 1
            );
            CREATE INDEX IF NOT EXISTS idx_key_hash ON free_keys(key_hash);
            CREATE INDEX IF NOT EXISTS idx_enabled ON free_keys(enabled, expires_at);
            CREATE TABLE IF NOT EXISTS request_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key_hash TEXT NOT NULL,
                model TEXT,
                tokens_in INTEGER DEFAULT 0,
                tokens_out INTEGER DEFAULT 0,
                created_at TEXT
            );
        """)

def generate_key():
    """生成免费 API Key, sk-free-前缀方便区分"""
    random_part = secrets.token_hex(16)
    api_key = f"sk-free-{random_part}"
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()[:16]
    return api_key, key_hash

def create_free_key(user_email="", tier="free"):
    """创建新的免费 Key"""
    api_key, key_hash = generate_key()
    now = datetime.utcnow()
    expires = now + timedelta(days=90)  # 90天有效期

    limits = {"free": 50, "basic": 200, "pro": 1000}
    daily_limit = limits.get(tier, 50)

    with get_db() as db:
        db.execute("""
            INSERT INTO free_keys (api_key, key_hash, user_email, tier, daily_limit,
            requests_today, last_reset_date, created_at, expires_at)
            VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?)
        """, (api_key, key_hash, user_email, tier, daily_limit,
              now.strftime("%Y-%m-%d"), now.isoformat(), expires.isoformat()))
    return {"api_key": api_key, "tier": tier, "daily_limit": daily_limit, "expires_at": expires.isoformat()}

def validate_key(api_key):
    """验证 Key 是否有效, 返回其信息"""
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()[:16]
    with get_db() as db:
        row = db.execute(
            "SELECT * FROM free_keys WHERE key_hash=? AND enabled=1 AND expires_at>?",
            (key_hash, datetime.utcnow().isoformat())
        ).fetchone()
        if not row:
            return None

        # 重置日用量
        today = datetime.utcnow().strftime("%Y-%m-%d")
        if row["last_reset_date"] != today:
            db.execute(
                "UPDATE free_keys SET requests_today=0, last_reset_date=? WHERE key_hash=?",
                (today, key_hash)
            )
            requests_today = 0
        else:
            requests_today = row["requests_today"]

        return {
            "valid": True,
            "tier": row["tier"],
            "daily_limit": row["daily_limit"],
            "requests_today": requests_today,
            "remaining": max(row["daily_limit"] - requests_today, 0),
            "expires_at": row["expires_at"],
        }

def consume_request(api_key, model="unknown", tokens_in=0, tokens_out=0):
    """消耗一次请求额度"""
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()[:16]
    with get_db() as db:
        # 检查并重置每日
        today = datetime.utcnow().strftime("%Y-%m-%d")
        row = db.execute("SELECT * FROM free_keys WHERE key_hash=?", (key_hash,)).fetchone()
        if not row:
            return False

        if row["last_reset_date"] != today:
            db.execute("UPDATE free_keys SET requests_today=0, last_reset_date=? WHERE key_hash=?", (today, key_hash))

        db.execute("UPDATE free_keys SET requests_today=requests_today+1, total_requests=total_requests+1 WHERE key_hash=?", (key_hash,))

        # 记日志
        db.execute("INSERT INTO request_log (key_hash, model, tokens_in, tokens_out, created_at) VALUES (?,?,?,?,?)",
                   (key_hash, model, tokens_in, tokens_out, datetime.utcnow().isoformat()))
    return True

def get_stats():
    """获取系统统计"""
    with get_db() as db:
        total_keys = db.execute("SELECT COUNT(*) as c FROM free_keys").fetchone()["c"]
        active_keys = db.execute("SELECT COUNT(*) as c FROM free_keys WHERE enabled=1 AND expires_at>?", (datetime.utcnow().isoformat(),)).fetchone()["c"]
        today_requests = db.execute(
            "SELECT COUNT(*) as c FROM request_log WHERE created_at>?",
            (datetime.utcnow().strftime("%Y-%m-%d"),)
        ).fetchone()["c"]
    return {"total_keys": total_keys, "active_keys": active_keys, "today_requests": today_requests}

def cleanup_expired():
    """清理过期 Key"""
    with get_db() as db:
        db.execute("UPDATE free_keys SET enabled=0 WHERE expires_at<?", (datetime.utcnow().isoformat(),))

# 初始化
init_db()
print("[KeyManager] 免费Key管理系统已就绪")
