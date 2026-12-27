import os
import aiosqlite

SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    balance_usd REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    price_usd REAL NOT NULL,
    photo_file_id TEXT,
    is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS topup_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    amount_usd REAL NOT NULL,
    dash_amount REAL NOT NULL,
    dash_rate REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending', -- pending | approved | cancelled
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    city TEXT NOT NULL,
    package_size TEXT NOT NULL, -- 1E | 2E
    price_usd REAL NOT NULL,
    dash_amount REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'created', -- created | cancelled | paid
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);
"""


class Database:
    def __init__(self, path: str) -> None:
        self.path = path

    async def init(self) -> None:
        parent = os.path.dirname(self.path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        async with aiosqlite.connect(self.path) as db:
            await db.executescript(SCHEMA_SQL)
            await db.commit()

    async def ensure_user(self, user_id: int, username: str | None) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, username) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET username=excluded.username
                """,
                (user_id, username),
            )
            await db.commit()

    async def get_balance(self, user_id: int) -> float:
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute("SELECT balance_usd FROM users WHERE user_id=?", (user_id,))
            row = await cur.fetchone()
            return float(row[0]) if row else 0.0

    async def add_balance(self, user_id: int, delta_usd: float) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "UPDATE users SET balance_usd = balance_usd + ? WHERE user_id=?",
                (delta_usd, user_id),
            )
            await db.commit()

    async def create_topup(self, user_id: int, amount_usd: float, dash_amount: float, rate: float) -> int:
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute(
                """
                INSERT INTO topup_requests (user_id, amount_usd, dash_amount, dash_rate)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, amount_usd, dash_amount, rate),
            )
            await db.commit()
            return cur.lastrowid

    async def cancel_topup(self, topup_id: int, user_id: int) -> bool:
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute(
                """
                UPDATE topup_requests SET status='cancelled'
                WHERE id=? AND user_id=? AND status='pending'
                """,
                (topup_id, user_id),
            )
            await db.commit()
            return cur.rowcount > 0

    async def approve_topup(self, topup_id: int) -> tuple[int, float] | None:
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute(
                "SELECT user_id, amount_usd, status FROM topup_requests WHERE id=?",
                (topup_id,),
            )
            row = await cur.fetchone()
            if not row or row[2] != "pending":
                return None
            user_id, amount_usd = int(row[0]), float(row[1])
            await db.execute("UPDATE topup_requests SET status='approved' WHERE id=?", (topup_id,))
            await db.execute(
                "UPDATE users SET balance_usd = balance_usd + ? WHERE user_id=?",
                (amount_usd, user_id),
            )
            await db.commit()
            return user_id, amount_usd
