import logging
from dataclasses import replace
from pathlib import Path

import aiosqlite
from scrapy.exceptions import DropItem
from scrapy.exceptions import NotConfigured

from parsers.base import BaseItem

logging.getLogger('aiosqlite').setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


class ValidationPipeline:
    REQUIRED_FIELDS: tuple[str, ...] = ("model", "name", "registration")
    STRING_FIELDS: tuple[str, ...] = (
        "model",
        "name",
        "registered",
        "engine",
        "range",
        "exterior",
        "fuel",
        "transmission",
        "registration",
        "upholstery",
    )

    def process_item(self, item: BaseItem) -> BaseItem:
        item = self._strip_strings(item)
        self._validate_required(item)
        item = self._normalize_mileage(item)
        item = self._normalize_fuel(item)
        return item

    def _validate_required(self, item: BaseItem) -> None:
        missing = [
            field_name
            for field_name in self.REQUIRED_FIELDS
            if not self._has_value(getattr(item, field_name, None))
        ]
        if missing:
            spider_message = ", ".join(missing)
            raise DropItem(f"Missing required field(s): {spider_message}")

    def _strip_strings(self, item: BaseItem) -> BaseItem:
        updates: dict[str, object] = {}

        for field_name in self.STRING_FIELDS:
            value = getattr(item, field_name, None)
            updates[field_name] = self._clean_string(value)

        return replace(item, **updates)

    def _normalize_mileage(self, item: BaseItem) -> BaseItem:
        value = item.mileage
        normalized = self._parse_int(value)
        return replace(item, mileage=normalized)

    def _normalize_fuel(self, item: BaseItem) -> BaseItem:
        value = self._clean_string(item.fuel)
        return replace(item, fuel=value.lower() if value else None)

    @staticmethod
    def _clean_string(value: object) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        return text or None

    @staticmethod
    def _parse_int(value: object) -> int | None:
        if value is None:
            return None
        if isinstance(value, int):
            return value

        text = str(value).replace(",", "").replace(" ", "").strip()
        return int(text) if text.isdigit() else None

    @staticmethod
    def _has_value(value: object) -> bool:
        if value is None:
            return False
        if isinstance(value, str):
            return bool(value.strip())
        return True


class ItemSaveToDatabasePipeline:

    def __init__(
            self,
            db_path: Path,
    ):
        self.db_path = db_path
        self.connection = None

    @classmethod
    def from_crawler(cls, crawler):
        db_path = crawler.settings.get('DATABASE_URI')
        if not db_path:
            raise NotConfigured('DATABASE_URI is required in settings')
        if isinstance(db_path, str):
            db_path = Path(db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return cls(db_path=db_path)

    async def open_spider(self):
        self.connection = await aiosqlite.connect(self.db_path)
        await self._create_table()
        logger.info(f'Connected to database: {self.db_path}')

    async def close_spider(self):
        await self.connection.close()
        logger.info('Database connection closed')

    async def _create_table(self):
        await self.connection.execute('''
            CREATE TABLE IF NOT EXISTS cars (
                registration TEXT PRIMARY KEY,  -- PK
                model        TEXT,
                name         TEXT,
                mileage      INTEGER,
                registered   TEXT,
                engine       TEXT,
                range        TEXT,
                exterior     TEXT,
                fuel         TEXT,
                transmission TEXT,
                upholstery   TEXT
            )
        ''')
        await self.connection.commit()

    async def process_item(self, item: BaseItem):
        try:
            await self.connection.execute('''
                INSERT INTO cars 
                (registration, model, name, mileage, registered, engine, 
                 range, exterior, fuel, transmission, upholstery)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(registration) DO UPDATE SET
                    model        = excluded.model,
                    name         = excluded.name,
                    mileage      = excluded.mileage,
                    registered   = excluded.registered,
                    engine       = excluded.engine,
                    range        = excluded.range,
                    exterior     = excluded.exterior,
                    fuel         = excluded.fuel,
                    transmission = excluded.transmission,
                    upholstery   = excluded.upholstery
            ''', (
                item.registration,
                item.model,
                item.name,
                item.mileage,
                item.registered,
                item.engine,
                item.range,
                item.exterior,
                item.fuel,
                item.transmission,
                item.upholstery,
            ))
            await self.connection.commit()

            logger.debug(f'Saved - {item.registration}: {item.model} {item.name}')

        except Exception as e:
            logger.error(f'Database error: {e}')

        return item
