import sqlite3

DB_NAME = "leads.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        # Таблица ключевых слов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT UNIQUE,
                category TEXT
            )
        """)
        # Таблица стоп-слов (чтобы отсеивать спам и конкурентов)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stopwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT UNIQUE
            )
        """)
        # Предзаполняем базовыми ключами, если таблица пустая
        cursor.execute("SELECT COUNT(*) FROM keywords")
        if cursor.fetchone()[0] == 0:
            default_keys = [
                ("нужен сайт", "Сайт"), ("сделать сайт", "Сайт"),
                ("разработка сайта", "Сайт"), ("создать лендинг", "Сайт"),
                ("сверстать", "Сайт"), ("сайт под ключ", "Сайт"),
                ("нужен бот", "Бот"), ("сделать бота", "Бот"),
                ("разработать бота", "Бот"), ("телеграм бот", "Бот"),
                ("tg бот", "Бот"), ("чат-бот", "Бот"), ("бот на python", "Бот")
            ]
            cursor.executemany("INSERT OR IGNORE INTO keywords (word, category) VALUES (?, ?)", default_keys)

            default_stops = [
                ("сделаю сайт",), ("разработаю бота",), ("наши услуги",),
                ("портфолио",), ("обращайтесь в лс",), ("создам для вас",)
            ]
            cursor.executemany("INSERT OR IGNORE INTO stopwords (word) VALUES (?)", default_stops)
        conn.commit()

def get_keywords() -> list[tuple[str, str]]:
    with sqlite3.connect(DB_NAME) as conn:
        return conn.execute("SELECT word, category FROM keywords").fetchall()

def get_stopwords() -> list[str]:
    with sqlite3.connect(DB_NAME) as conn:
        return [row[0] for row in conn.execute("SELECT word FROM stopwords").fetchall()]

def add_keyword(word: str, category: str):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT OR IGNORE INTO keywords (word, category) VALUES (?, ?)", (word.lower().strip(), category))

def add_stopword(word: str):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT OR IGNORE INTO stopwords (word) VALUES (?)", (word.lower().strip(),))
