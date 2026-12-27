from pathlib import Path

# ==================================================
# CONFIG PARAMS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

#Google OAuth credentials from Platform, they are a reference to the application
CREDENTIALS_FILE = BASE_DIR / ".credentials.json"

#This user token is created and uthorized 
TOKEN_FILE = BASE_DIR / ".token.json"

# Read calendars, and read/write events
SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events"
]

# Name shown in the title
USER_NAME = "Riccardo"

CACHE_FILE = BASE_DIR / ".cache.json"
CACHE_MAX_ENTRIES = 12
COLORS_CACHE_DAYS = 7
HOLIDAYS_CACHE_DAYS = 30

LOG_FILE = BASE_DIR / "hemera.log"

DEFAULT_MAX = 10
TRUE_MAX = 100
DEFAULT_COLOR = "#4285F4"

# You might add multiple holiday calendars at the same time, for example uncommenting the spanish one below
# Mind that you would get duplicates when some holidays are comparted between the two
HOLIDAY_CALENDARS = [
    "it.italian#holiday@group.v.calendar.google.com",
#    "es.spain#holiday@group.v.calendar.google.com",
]

# Calendar used when --calendar is not passed
DEFAULT_CALENDAR = "primary"

# Here you could make some aliases for --calendar, so you don't have to type the IDs.
# The ID is in Google Calendar: Settings > your calendar > Integrate calendar.
# Here are a couple of examples, uncomment and change them:
CALENDAR_ALIASES = {
#    "work": "name.surname@company.com",
#    "family": "abc123@group.calendar.google.com",
}

HOLIDAY_COLOR = "#F4B400"

# Width of a day in the month view
CELL_WIDTH = 7

# Maximum dots per day: 3 spaced dots take 5 columns of the cell
MAX_MARKERS = 3
