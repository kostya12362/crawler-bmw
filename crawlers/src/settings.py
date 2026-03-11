from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent

BOT_NAME = "cars_extractor"

SPIDER_MODULES = ["spiders"]
NEWSPIDER_MODULE = "spiders"

ADDONS = {}

# Obey robots.txt rules
ROBOTSTXT_OBEY = False
DATABASE_URI = ROOT_DIR / 'tmp' / 'bmw_cars.db'

ITEM_PIPELINES = {
    'pipelines.base.ValidationPipeline': 100,
    'pipelines.base.ItemSaveToDatabasePipeline': 200,
}

RANDOM_USER_AGENT_ENABLED = True

DOWNLOADER_MIDDLEWARES = {
    "middlewares.base.RandomUserAgentMiddleware": 300,
    'middlewares.bmw.BmwScraperHeaderBuildMiddleware': 400,
}

FEED_EXPORT_ENCODING = "utf-8"
