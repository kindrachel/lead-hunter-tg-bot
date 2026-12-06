import os
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent / '.env'
load_dotenv(dotenv_path=env_path)

@dataclass(frozen=True)
class BotConfig:
    token: str
    admin_id: int
    db_url: str

@dataclass(frozen=True)
class UBConfig:
    id: int
    hash: str

def load_botconfig() -> BotConfig:
    return BotConfig(
        token=os.getenv('BOT_TOKEN') or '',
        admin_id=int(os.getenv('ADMIN_ID') or 0),
        db_url=os.getenv('DATABASE_URL') or 'sqlite:///leads.db'
    )

def load_ubconfig() -> UBConfig:
    return UBConfig(
        id=int(os.getenv('API_ID') or 0),
        hash=os.getenv('API_HASH') or ''
    )
