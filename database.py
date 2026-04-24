import aiosqlite

class Database:
    def __init__(self, db_path="casino.db"):
        self.db_path = db_path

    async def create_tables(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    balance INTEGER DEFAULT 100,
                    username TEXT
                )
            """)
            await db.commit()

    async def get_user(self, user_id):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,)) as cursor:
                return await cursor.fetchone()

    async def register_user(self, user_id, username):
        if not await self.get_user(user_id):
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("INSERT INTO users (user_id, username, balance) VALUES (?, ?, ?)", (user_id, username, 100))
                await db.commit()

    async def update_balance(self, user_id, amount):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
            await db.commit()

    async def set_balance(self, user_id, amount):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET balance = ? WHERE user_id = ?", (amount, user_id))
            await db.commit()
