import aiosqlite

class Database:
    def __init__(self, db_path="casino.db"):
        self.db_path = db_path

    async def create_tables(self):
        async with aiosqlite.connect(self.db_path) as db:
            # Таблица пользователей
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    balance INTEGER DEFAULT 100,
                    is_banned INTEGER DEFAULT 0,
                    reg_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Таблица активных дуэлей
            await db.execute("""
                CREATE TABLE IF NOT EXISTS duels (
                    duel_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    creator_id INTEGER,
                    opponent_id INTEGER DEFAULT NULL,
                    bet INTEGER,
                    game_type TEXT,
                    status TEXT DEFAULT 'waiting' -- waiting, active, finished
                )
            """)
            await db.commit()

    async def register_user(self, user_id, username):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,)) as cursor:
                if not await cursor.fetchone():
                    await db.execute("INSERT INTO users (user_id, username, balance) VALUES (?, ?, ?)", (user_id, username, 100))
                    await db.commit()

    async def get_user(self, user_id):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
                return await cursor.fetchone()

    async def update_balance(self, user_id, amount):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
            await db.commit()

    async def set_balance(self, user_id, amount):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET balance = ? WHERE user_id = ?", (amount, user_id))
            await db.commit()

    async def get_all_users(self):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT user_id FROM users") as cursor:
                return await cursor.fetchall()

    async def toggle_ban(self, user_id, status):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET is_banned = ? WHERE user_id = ?", (status, user_id))
            await db.commit()

    # Методы для дуэлей
    async def create_duel(self, creator_id, bet, game_type):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "INSERT INTO duels (creator_id, bet, game_type) VALUES (?, ?, ?)", 
                (creator_id, bet, game_type)
            )
            await db.commit()
            return cursor.lastrowid

    async def get_active_duels(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM duels WHERE status = 'waiting'") as cursor:
                return await cursor.fetchall()

    async def join_duel(self, duel_id, opponent_id):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE duels SET opponent_id = ?, status = 'active' WHERE duel_id = ?", 
                (opponent_id, duel_id)
            )
            await db.commit()

    async def finish_duel(self, duel_id):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE duels SET status = 'finished' WHERE duel_id = ?", (duel_id,))
            await db.commit()
            
    async def get_duel(self, duel_id):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM duels WHERE duel_id = ?", (duel_id,)) as cursor:
                return await cursor.fetchone()
