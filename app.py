#!/usr/bin/env python3

import argparse
import calendar
import sys
import traceback
from datetime import date, datetime, time, timedelta
from pathlib import Path

from colorama import Fore, Style, init
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# ==================================================
# CONFIGURATION
# ==================================================

init(autoreset=True)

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
DEFAULT_COLOR = "#4285F4"

# You might add multiple holiday calendars at the same time, for example uncommenting the spanish one below
# Mind that you would get duplicates when some holidays are comparted between the two
HOLIDAY_CALENDARS = [
    "it.italian#holiday@group.v.calendar.google.com",
#    "es.spain#holiday@group.v.calendar.google.com",
]

HOLIDAY_COLOR = "#F4B400"

# Width of a day in the month view
CELL_WIDTH = 10

# Maximum dots per day: 4 spaced dots take 7 columns of the cell
MAX_MARKERS = 4

# ==================================================
# COMMAND LINE ARGUMENTS
# ==================================================

def parse_arguments():

    parser = argparse.ArgumentParser(
        description="Personal Google Calendar terminal app"
    )

    period = parser.add_mutually_exclusive_group()

    period.add_argument(
        "--day",
        nargs="?",
        const="current",
        metavar="YYYYMMDD",
        help="Display a specific day (default: today)"
    )

    period.add_argument(
        "--week",
        nargs="?",
        const="current",
        metavar="YYYYWW",
        help="Display a specific ISO week (default: current week)"
    )

    period.add_argument(
        "--month",
        nargs="?",
        const="current",
        metavar="YYYYMM",
        help="Display a specific month (default: current month)"
    )

    period.add_argument(
        "--year",
        nargs="?",
        const=date.today().year,
        type=int,
        metavar="YYYY",
        help="Display a specific year (default: current year)"
    )

    mode = parser.add_mutually_exclusive_group()

    mode.add_argument(
        "--past",
        action="store_true",
        help="Display past events, newest first"
    )

    mode.add_argument(
        "--all",
        action="store_true",
        help="Display past and upcoming events"
    )

    parser.add_argument(
        "--max",
        dest="max_events",
        type=int,
        default=DEFAULT_MAX,
        help="Maximum number of events to display (default: 10)"
    )

    parser.add_argument(
        "--nocal",
        action="store_true",
        help="Hide calendar visualization and display only events as a list"
    )

    args = parser.parse_args()

    if not 1 <= args.max_events <= 100:
        parser.error("--max must be between 1 and 100")

    # Validate selected dates
    try:

        if args.week and args.week != "current" and len(args.week) != 6:
            raise ValueError

        if args.month and args.month != "current" and len(args.month) != 6:
            raise ValueError

        get_period(args)

    except (ValueError, OverflowError):
        parser.error("Invalid date format or value")

    return args

# ==================================================
# AUTHENTICATION
# ==================================================

def authenticate():

    # Check that Google OAuth credentials exist
    if not CREDENTIALS_FILE.exists():

        raise FileNotFoundError(
            "Google OAuth credentials not found!\n"
            "Download your OAuth client JSON from "
            "Google Cloud Console and save it as "
            ".credentials.json"
        )

    # Load existing token
    if TOKEN_FILE.exists():

        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES
        )

        # Existing credentials are still valid
        if creds.valid:
            return creds

        # Refresh expired access token
        if creds.expired and creds.refresh_token:

            try:

                creds.refresh(Request())
                TOKEN_FILE.write_text(creds.to_json())
                return creds

            except RefreshError:

                print(
                    Fore.YELLOW +
                    "Token no longer valid, please log in again."
                )

    # Start a new OAuth authentication flow
    flow = InstalledAppFlow.from_client_secrets_file(
        str(CREDENTIALS_FILE),
        SCOPES
    )

    creds = flow.run_local_server(port=0)

    # Save newly generated token
    TOKEN_FILE.write_text(creds.to_json())

    return creds


def get_calendar_service():

    return build(
        "calendar",
        "v3",
        credentials=authenticate(),
        cache_discovery=False
    )


# ==================================================
# DATE HELPERS
# ==================================================

def local_datetime(day):

    return datetime.combine(
        day,
        time.min
    ).astimezone()


def get_period(args):
    """Return (kind, start, end); end is exclusive."""

    today = date.today()

    if args.day:
        start = (
            today if args.day == "current"
            else datetime.strptime(args.day, "%Y%m%d").date()
        )
        return "day", start, start + timedelta(days=1)

    if args.week:
        if args.week == "current":
            start = today - timedelta(days=today.weekday())
        else:
            start = date.fromisocalendar(
                int(args.week[:4]), int(args.week[4:]), 1
            )
        return "week", start, start + timedelta(days=7)

    if args.year is not None:
        return "year", date(args.year, 1, 1), date(args.year + 1, 1, 1)

    if args.month and args.month != "current":
        start = datetime.strptime(args.month, "%Y%m").date()
    else:
        start = today.replace(day=1)

    return "month", start, (start + timedelta(days=32)).replace(day=1)


def period_label(kind, start):

    if kind == "day":
        return start.strftime("%A, %d %B %Y").upper()

    if kind == "week":
        iso = start.isocalendar()
        return f"WEEK {iso.week} - {iso.year}"

    if kind == "month":
        return start.strftime("%B %Y").upper()

    return f"YEAR {start.year}"


def event_start_datetime(event):

    start = event["start"]

    if "dateTime" in start:

        return datetime.fromisoformat(
            start["dateTime"].replace("Z", "+00:00")
        ).astimezone()

    event_date = date.fromisoformat(start["date"])

    return local_datetime(event_date)


def event_end_datetime(event):

    end = event.get("end", {})

    if "dateTime" in end:

        return datetime.fromisoformat(
            end["dateTime"].replace("Z", "+00:00")
        ).astimezone()

    if "date" in end:

        return local_datetime(
            date.fromisoformat(end["date"])
        )

    return event_start_datetime(event)


# ==================================================
# GOOGLE CALENDAR COLORS
# ==================================================

def get_calendar_colors(service):

    try:

        palette = service.colors().get().execute()

        colors = palette.get("event", {})

        calendar_info = service.calendarList().get(
            calendarId="primary"
        ).execute()

        default_color = calendar_info.get(
            "backgroundColor",
            DEFAULT_COLOR
        )

        return colors, default_color

    except Exception as error:

        print(
            Fore.YELLOW +
            f"Warning: Could not retrieve colors: {error}"
        )

        return {}, DEFAULT_COLOR


def get_event_color(event, colors, default_color):

    if event.get("_is_holiday"):
        return HOLIDAY_COLOR

    color_id = event.get("colorId")

    if color_id and color_id in colors:

        return colors[color_id].get(
            "background",
            default_color
        )

    return default_color


def rgb_color(hex_color):

    try:

        value = hex_color.lstrip("#")

        if len(value) != 6:
            return Fore.CYAN

        r = int(value[0:2], 16)
        g = int(value[2:4], 16)
        b = int(value[4:6], 16)

        return f"\033[38;2;{r};{g};{b}m"

    except (ValueError, AttributeError):

        return Fore.CYAN


# ==================================================
# FETCH GOOGLE CALENDAR EVENTS
# ==================================================

def fetch_events(service, start, end, calendar_id):

    events = []
    page_token = None

    while True:

        result = service.events().list(
            calendarId=calendar_id,
            timeMin=local_datetime(start).isoformat(),
            timeMax=local_datetime(end).isoformat(),
            singleEvents=True,
            orderBy="startTime",
            maxResults=2500,
            pageToken=page_token
        ).execute()

        events.extend(
            event
            for event in result.get("items", [])
            if event.get("status") != "cancelled"
        )

        page_token = result.get("nextPageToken")

        if not page_token:
            return events


def fetch_all_calendars(service, start, end):

    events = fetch_events(service, start, end, "primary")

    for calendar_id in HOLIDAY_CALENDARS:

        try:

            holidays = fetch_events(service, start, end, calendar_id)

        except Exception as error:

            print(
                Fore.YELLOW +
                f"\nWarning: Could not load holiday calendar "
                f"{calendar_id}: {error}"
            )
            continue

        for event in holidays:
            event["_is_holiday"] = True

        events.extend(holidays)

    return sorted(events, key=event_start_datetime)


# ==================================================
# UPCOMING AND PAST EVENTS
# ==================================================

def select_events(events, args, start, end):

    now = datetime.now().astimezone()

    if args.past:
        selected = [
            e for e in events if event_end_datetime(e) <= now
        ][::-1]
        section = "PAST EVENTS"

    elif args.all:
        selected = events
        section = "ALL EVENTS"

    elif start <= date.today() < end:
        selected = [
            e for e in events if event_end_datetime(e) > now
        ]
        section = "COMING EVENTS"

    else:
        selected = events
        section = "EVENTS"

    return selected[:args.max_events], section


# ==================================================
# EVENT DAY COLORS
# ==================================================

def get_event_days(events, colors, default_color):
    """Map each day to one color per event, in chronological order."""

    event_days = {}

    for event in events:

        start = event_start_datetime(event)
        end = event_end_datetime(event)

        current_day = start.date()

        # Google Calendar end times are exclusive
        last_day = (
            end - timedelta(microseconds=1)
        ).date()

        color = get_event_color(
            event,
            colors,
            default_color
        )

        while current_day <= last_day:

            event_days.setdefault(current_day, []).append(color)

            current_day += timedelta(days=1)

    return event_days


def display_markers(event_day, event_days, width=0):
    """Return one dot per event, centered in width (color codes ignored)."""

    day_colors = event_days.get(event_day, [])

    dots = [
        rgb_color(color) + "●" + Style.RESET_ALL
        for color in day_colors[:MAX_MARKERS]
    ]

    # Show "+" when there are more events than dots
    if len(day_colors) > MAX_MARKERS:
        dots[-1] = "+"

    # Spaced dots always have an odd length (1, 3, 5, 7),
    # so every group shares the same center column
    length = max(2 * len(dots) - 1, 0)
    space = max(width - length, 0)
    left = space // 2

    return " " * left + " ".join(dots) + " " * (space - left)


# ==================================================
# MONTH CALENDAR
# ==================================================

def display_month_calendar(event_days, year, month):

    cal = calendar.Calendar(
        firstweekday=calendar.MONDAY
    )

    print()

    print(
        Fore.CYAN + Style.BRIGHT +
        f"{calendar.month_name[month].upper()} {year}".center(7 * CELL_WIDTH)
    )

    headers = [
        "Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"
    ]

    print(
        Fore.WHITE + Style.BRIGHT +
        "".join(f"{day:^{CELL_WIDTH}}" for day in headers)
    )

    for week in cal.monthdayscalendar(year, month):

        date_line = ""
        marker_line = ""

        for day in week:

            if day == 0:
                date_line += " " * CELL_WIDTH
                marker_line += " " * CELL_WIDTH
                continue

            current_date = date(year, month, day)

            number = f"{day:^{CELL_WIDTH}}"

            if current_date == date.today():

                number = (
                    Fore.GREEN + Style.BRIGHT +
                    number +
                    Style.RESET_ALL
                )

            date_line += number

            marker_line += display_markers(
                current_date,
                event_days,
                width=CELL_WIDTH
            )

        print(date_line)
        print(marker_line)


# ==================================================
# WEEK CALENDAR
# ==================================================

def display_week_calendar(event_days, monday):

    print()

    iso = monday.isocalendar()

    print(
        Fore.CYAN + Style.BRIGHT +
        f"WEEK {iso.week} - {iso.year}".center(70)
    )

    print("-" * 70)

    today = date.today()

    for offset in range(7):

        current = monday + timedelta(days=offset)

        weekday = current.strftime("%a")

        day_label = f"{current.strftime('%d %b'):<15}"

        if current == today:

            day_label = (
                Fore.GREEN + Style.BRIGHT +
                day_label +
                Style.RESET_ALL
            )

        markers = display_markers(
            current,
            event_days
        )

        print(
            f"{weekday:<5} {day_label} {markers}"
        )


# ==================================================
# CALENDAR DISPLAY
# ==================================================

def display_calendar(args, kind, start, event_days):

    # A single day needs no calendar: the event list is enough
    if args.nocal or kind == "day":
        return

    if kind == "week":

        display_week_calendar(event_days, start)

    elif kind == "month":

        display_month_calendar(
            event_days,
            start.year,
            start.month
        )

    # Year view: no calendar visualization

    print()

    print(
        Fore.GREEN + Style.BRIGHT +
        f"TODAY: {date.today().strftime('%A, %d %B %Y')}"
    )

    print(
        Fore.WHITE +
        "● One dot per event / holiday"
    )


# ==================================================
# EVENT LIST DISPLAY
# ==================================================

def display_events(
    events,
    label,
    colors,
    default_color,
    section
):

    print()

    print(
        Fore.CYAN + Style.BRIGHT +
        f"{section} - {label}"
    )

    print("-" * 70)

    if not events:

        print(
            Fore.YELLOW + "No events."
        )

        return

    for event in events:

        start = event["start"]

        if "dateTime" in start:

            dt = event_start_datetime(event)

            event_date = dt.strftime("%d %b")
            event_time = dt.strftime("%H:%M")

        else:

            dt = date.fromisoformat(start["date"])

            event_date = dt.strftime("%d %b")
            event_time = "All day"

        title = event.get(
            "summary",
            "Untitled event"
        )

        color = get_event_color(
            event,
            colors,
            default_color
        )

        colored_title = (
            rgb_color(color) +
            title +
            Style.RESET_ALL
        )

        if event.get("_is_holiday"):

            colored_title = (
                Fore.YELLOW + Style.BRIGHT +
                "[HOLIDAY] " +
                Style.RESET_ALL +
                colored_title
            )

        print(
            Fore.WHITE + f"{event_date:<10}" +
            Fore.YELLOW + f"{event_time:<12}" +
            colored_title
        )

    print()


# ==================================================
# MAIN
# ==================================================

def main():

    args = parse_arguments()

    # Clears the bash terminal and puts the calendar on top
    # os.system(
    #     "cls" if os.name == "nt" else "clear"
    # )

    print(
        Fore.CYAN + Style.BRIGHT +
        "\n       Riccardo's Google Calendar\n"
    )

    try:

        print(
            Fore.WHITE +
            "Connecting to Google Calendar..."
        )

        # Authentication
        service = get_calendar_service()

        # Retrieve Google Calendar colors
        colors, default_color = get_calendar_colors(
            service
        )

        # Fetch every event of the selected period
        kind, start, end = get_period(args)

        calendar_events = fetch_all_calendars(service, start, end)

        # Filter and limit only the printed list
        events, section = select_events(
            calendar_events, args, start, end
        )

        # Build event markers for the selected period
        event_days = get_event_days(
            calendar_events,
            colors,
            default_color
        )

        # Display the selected calendar
        display_calendar(
            args,
            kind,
            start,
            event_days
        )

        # Display the selected events
        display_events(
            events,
            period_label(kind, start),
            colors,
            default_color,
            section
        )

    except FileNotFoundError as error:

        print(
            Fore.RED +
            f"Error: {error}"
        )
        sys.exit(1)

    except Exception:

        print(
            Fore.RED +
            "Something went wrong:"
        )
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
