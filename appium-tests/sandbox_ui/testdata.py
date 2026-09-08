"""Central UI test data: what the app must show. Map prices carry a leading tilde; history prices do not.

What the user types (phones, codes, addresses) is written in the scenarios, so a
reader sees the input next to the check.
"""

PHONE = "999999999"
VALID_OTP = "1234"
WRONG_OTP = "9999"
WRONG_OTP_ERROR = "Invalid code"
PHONE_VALIDATION_ERROR = "Enter a valid phone number"
PASSKEY_PROMO_TITLE = "Fast and secure sign-in with a passkey"

PICKUP = "Oak Avenue"

# What every failed data call shows while the backend_error sandbox state is on.
BACKEND_ERROR_MESSAGE = "HTTP 500: Internal Server Error"
EMPTY_DESTINATION_HINT = "Enter a destination to see tariffs"
PULL_TO_REFRESH_HINT = "Pull down to refresh tariffs"

# Whitespace-only input: both the destination gate on the map and the driver
# signup submit trim it down to empty.
WHITESPACE_ONLY = "   "

DRIVER_FOUND_TITLE = "Driver found"
RIDE_COMPLETED_TITLE = "Ride completed"
RIDE_CANCELLED_STATUS = "Ride cancelled"
NO_CARS_FOUND_MESSAGE = "No cars found for this route"
YELLOW_PRICE_IN_HISTORY = "29.70 €"

# Seeded backend order history (no tilde). Keys are order ids.
PAST_ORDERS = {1: "29.70 €", 2: "14.50 €", 3: "9.80 €"}
PAST_ORDER_ROUTES = {
    1: "Oak Avenue → Market Street",
    2: "City Center → Airport Terminal",
    3: "Pine Street → River Road",
}

# Notification messages by notification title.
NOTIFICATION_MESSAGES = {
    "Ride completed": "Oak Avenue → Market Street · 29.70 €",
    "Driver found": "Alex Morgan arrives in 4 min · Toyota Corolla",
    "Ride cancelled": "Oak Avenue → Market Street",
}

SUPPORT_FIRST_FAQ_ANSWER = (
    "Enter a destination, choose a tariff, then tap Order. Pull down to refresh the tariff list."
)
SUPPORT_CHAT_STATUS = "Sandbox chat started. A support specialist will reply here."
SUPPORT_EMAIL_STATUS = "Email draft prepared for support@sandbox.qa."

# Driver signup (the classic View screen; strings from res/values/strings.xml).
DRIVER_SIGNUP_EMPTY_ERROR = "Fill in all fields"
DRIVER_SIGNUP_SUCCESS = "Application submitted"

RIDE_NAMES = {1: "Yellow", 2: "Turquoise", 3: "Minivan"}
TARIFF_PRICES_ON_MAP = {1: "~29.70 €", 2: "~34.54 €", 3: "~39.05 €"}


def ride_id(name: str) -> int:
    """Ride id of a tariff by its catalog name, so scenarios can name tariffs instead of ids."""
    for ride, ride_name in RIDE_NAMES.items():
        if ride_name == name:
            return ride
    raise ValueError(f"Unknown tariff {name!r}; expected one of {list(RIDE_NAMES.values())}")
