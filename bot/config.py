import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    bot_token: str
    admin_ids: set[int]
    db_path: str
    rate_cache_ttl: int = 120  # վայրկյան


def load_config() -> Config:
    token = os.environ["BOT_TOKEN"]
    raw_admins = os.environ.get("ADMIN_IDS", "")
    admin_ids = {int(x.strip()) for x in raw_admins.split(",") if x.strip().isdigit()}
    db_path = os.environ.get("DB_PATH", "/var/data/bot.db")
    return Config(bot_token=token, admin_ids=admin_ids, db_path=db_path)
