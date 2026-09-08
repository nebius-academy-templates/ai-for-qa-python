"""Central API test data. Prices are integer euro cents, as on the wire."""

from dataclasses import asdict, dataclass, replace

PHONE = "+381 64 123 45 67"
VALID_OTP = "1234"
OTP_SENT_STATUS = "otp_sent"
DRIVER_NOT_FOUND_ERROR = "No cars found for this route"
DRIVER_FOUND_STATUS = "driver_found"
COMPLETED_STATUS = "completed"
CANCELLED_STATUS = "cancelled"
RESET_STATUS = "reset"

FROM = "Oak Avenue"
TO = "Market Street"


@dataclass(frozen=True)
class Tariff:
    id: int
    name: str
    seats: int
    price_cents: int
    category: str = "Official taxi"
    available: bool = True

    def wire(self) -> dict:
        """The ride option exactly as fake-api serializes it."""
        return {
            "id": self.id,
            "name": self.name,
            "seats": self.seats,
            "price": self.price_cents,
            "category": self.category,
            "available": self.available,
        }


YELLOW = Tariff(id=1, name="Yellow", seats=4, price_cents=2970)
TURQUOISE = Tariff(id=2, name="Turquoise", seats=4, price_cents=3454)
MINIVAN = Tariff(id=3, name="Minivan", seats=8, price_cents=3905)
TARIFFS = [YELLOW, TURQUOISE, MINIVAN]
TARIFF_NAMES = [tariff.name for tariff in TARIFFS]

DRIVER = {"name": "Alex Morgan", "car": "Toyota Corolla", "plate": "QA 1234", "etaMinutes": 4}


@dataclass(frozen=True)
class Order:
    id: int
    date: str
    from_: str
    to: str
    price_cents: int

    def wire(self) -> dict:
        """The order exactly as fake-api serializes it."""
        return {"id": self.id, "date": self.date, "from": self.from_, "to": self.to, "price": self.price_cents}


LATEST_SEEDED_ORDER = Order(id=1, date="June 12, 22:55", from_="Oak Avenue", to="Market Street", price_cents=2970)
SECOND_SEEDED_ORDER = Order(id=2, date="June 10, 09:14", from_="City Center", to="Airport Terminal", price_cents=1450)
OLDEST_SEEDED_ORDER = Order(id=3, date="June 2, 18:30", from_="Pine Street", to="River Road", price_cents=980)
SEEDED_ORDERS = [LATEST_SEEDED_ORDER, SECOND_SEEDED_ORDER, OLDEST_SEEDED_ORDER]
SEEDED_HISTORY_TOTAL_CENTS = sum(order.price_cents for order in SEEDED_ORDERS)  # 2970 + 1450 + 980
SLOW_BACKEND_MIN_MS = 7_000  # the slow state adds 8 s; healthy calls take about 600 ms

# Sandbox state ids. The API is tested as a black box, so the ids are
# spelled here rather than imported from the fake-api module.
SLOW_BACKEND_RESPONSE = "slow_backend_response"
DRIVER_NOT_FOUND = "driver_not_found"
REGION_UNAVAILABLE = "region_unavailable"


@dataclass(frozen=True)
class SandboxSnapshot:
    slow_backend_response: bool = False
    backend_error: bool = False
    car_unavailable: bool = False
    driver_not_found: bool = False
    intermittent_backend_delay: bool = False
    region_unavailable: bool = False

    def wire(self) -> dict:
        """The snapshot exactly as fake-api serializes it."""
        return asdict(self)


ALL_STATES_DISABLED = SandboxSnapshot()
SLOW_BACKEND_ENABLED = replace(ALL_STATES_DISABLED, slow_backend_response=True)
