from dataclasses import fields, dataclass
from typing import Any, Optional


@dataclass
class BaseItem:
    registration: str  # Registration plate, e.g. "WF73OBG"
    model: str
    name: str
    registered: str  # Registration date, e.g. "Dec 2023"
    exterior: str  # Exterior color, e.g. "Brooklyn Grey"
    fuel: str  # Fuel type, e.g. "Diesel", "ELECTRIC", "Petrol"
    transmission: str  # e.g. "Automatic"
    upholstery: str  # Interior material/color, e.g. "Black Sensafin Upholstery"
    engine: Optional[str] = None  # Engine capacity, e.g. "2,993 cc" (may be absent for electric cars)
    mileage: Optional[int] = None  # e.g. "8,143"
    range: Optional[str] = None  # Electric range (present only for electric cars, e.g. "300 miles")


class BaseParser:
    dataclass_type: Any

    @property
    def get_data(self) -> Any:
        kwargs = {}

        for f in fields(self.dataclass_type):
            # Get property
            value = getattr(self, f.name)

            # if field is dataclass
            if hasattr(f.type, '__dataclass_fields__'):
                kwargs[f.name] = value.parse() if value else None
            else:
                kwargs[f.name] = value

        return self.dataclass_type(**kwargs)
