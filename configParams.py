from pathlib import Path

# ==================================================
# CONFIG PARAMS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

#Google OAuth credentials from Platform, they are a reference to the application
CREDENTIALS_FILE = BASE_DIR / ".credentials.json"

#This user token is created and uthorized 
TOKEN_FILE = BASE_DIR / ".token.json"

# Read-only access to Google Calendar
SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly"
]

DEFAULT_MAX = 10
TRUE_MAX = 100
DEFAULT_COLOR = "#4285F4"

# You might add multiple holiday calendars at the same time, for example uncommenting the spanish one below
# Mind that you would get duplicates when some holidays are comparted between the two
HOLIDAY_CALENDARS = [
    "it.italian#holiday@group.v.calendar.google.com",
#    "es.spain#holiday@group.v.calendar.google.com",
]

HOLIDAY_COLOR = "#F4B400"

# Width of a day in the month view
CELL_WIDTH = 6

# Maximum dots per day: 4 spaced dots take 7 columns of the cell
MAX_MARKERS = 3
