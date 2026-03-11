from typing import AsyncGenerator

import scrapy
from scrapy.http import JsonResponse

from parsers.bmw import BaseItem, BmwItemParser


class BmwSpider(scrapy.Spider):
    name = "bmw"
    allowed_domains = ["usedcars.bmw.co.uk"]
    custom_settings = {
        'DOWNLOAD_DELAY': 1.5,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        'CONCURRENT_REQUESTS': 4,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 2,
        'RETRY_HTTP_CODES': [403, 429, 500, 502, 503, 504],
    }
    item_parser = BmwItemParser
    total_page = 5
    start_urls = [
        f"https://usedcars.bmw.co.uk/vehicle/api/list/?page={page}&size=23"
        for page in range(1, total_page + 1)
    ]

    async def parse(self, response: JsonResponse) -> AsyncGenerator[scrapy.Request, None]:
        data = response.json()
        for i in data['results']:
            yield scrapy.Request(
                url=f'https://usedcars.bmw.co.uk/vehicle/api/?advert_id={i['advert_id']}',
                callback=self.get_item
            )

    async def get_item(self, response: JsonResponse) -> AsyncGenerator[BaseItem, None]:
        parser = self.item_parser(response)
        item = parser.get_data
        yield item
