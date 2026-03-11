from scrapy.http import JsonResponse

from .base import BaseParser, BaseItem


class BmwItemParser(BaseParser):
    dataclass_type = BaseItem

    def __init__(self, response: JsonResponse) -> None:
        self.data = response.json()['vehicle']

    @property
    def model(self) -> str:
        return self.data["title"]

    @property
    def name(self) -> str:
        return self.data['sale_title']

    @property
    def mileage(self) -> int | None:
        value = self.data['condition_and_state']['mileage']
        return int(value) if value else None

    @property
    def registered(self) -> str:
        return self.data['dates']['registration']

    @property
    def engine(self) -> str:
        return self.data['engine']['size'].get('cc')

    @property
    def exterior(self) -> str:
        return self.data['colour']['manufacturer_colour']

    @property
    def fuel(self) -> str:
        value = self.data['engine']['fuel']
        return value.lower() if value else None

    @property
    def transmission(self) -> str:
        return self.data['specification']['transmission']

    @property
    def registration(self) -> str:
        return self.data['identification']['registration']

    @property
    def upholstery(self) -> str:
        return self.data['specification']['interior']

    @property
    def range(self):
        return self.data['battery']['range']['value']
