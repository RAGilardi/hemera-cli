#!/usr/bin/env python3

import calendar
import sys
import traceback
from datetime import date, datetime, timedelta

from colorama import Fore, Style, init

import configParams as cp
import dateHelpers as dh
from argsParser import parseArgs
from authenticate import getCalendarService

# ==================================================
# INIT
# ==================================================

init(autoreset=True)

# ==================================================
# GOOGLE CALENDAR COLORS
# ==================================================

def getCalendarColors(service):

    try:
        palette = service.colors().get().execute()

        colors = palette.get("event", {})

        calendarInfo = service.calendarList().get(calendarId="primary").execute()

        defaultColor = calendarInfo.get(
            "backgroundColor",
            cp.DEFAULT_COLOR
        )

        return colors, defaultColor

    except Exception as error:
        print(
            Fore.YELLOW +
            f"Warning: Could not retrieve colors: {error}"
        )

        return {}, cp.DEFAULT_COLOR


def getEventColor(event, colors, defaultColor):

    if event.get("_is_holiday"):
        return cp.HOLIDAY_COLOR

    colorId = event.get("colorId")

    if colorId and colorId in colors:
        return colors[colorId].get("background", defaultColor)

    return defaultColor


def rgbColor(hex_color):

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

def fetchEvents(service, start, end, calendar_id):

    events = []
    page_token = None

    while True:
        result = service.events().list(
            calendarId=calendar_id,
            timeMin=dh.localDatetime(start).isoformat(),
            timeMax=dh.localDatetime(end).isoformat(),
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


def fetchAllCalendars(service, start, end):

    events = fetchEvents(service, start, end, "primary")

    for calendar_id in cp.HOLIDAY_CALENDARS:
        try:
            holidays = fetchEvents(service, start, end, calendar_id)

        except Exception as error:
            print(Fore.YELLOW +
                  f"\nWarning: Could not load holiday calendar "
                  f"{calendar_id}: {error}")
            continue

        for event in holidays:
            event["_is_holiday"] = True

        events.extend(holidays)

    return sorted(events, key=dh.eventStartDatetime)

# ==================================================
# UPCOMING AND PAST EVENTS
# ==================================================

def selectEvents(events, args, start, end):

    now = datetime.now().astimezone()

    if args.past:
        selected = [e for e in events if dh.eventEndDatetime(e) <= now][::-1]
        section = "PAST EVENTS"

    elif args.all:
        selected = events
        section = "ALL EVENTS"

    elif start <= date.today() < end:
        selected = [e for e in events if dh.eventEndDatetime(e) > now]
        section = "COMING EVENTS"

    else:
        selected = events
        section = "EVENTS"

    return selected[:args.max_events], section

# ==================================================
# EVENT DAY COLORS
# ==================================================

def getEventDays(events, colors, defaultColor):
    #Map each day to one color per event, in chronological order
    eventDays = {}

    for event in events:
        start = dh.eventStartDatetime(event)
        end = dh.eventEndDatetime(event)
        currentDay = start.date()

        # Google Calendar end times are exclusive
        lastDay = (end - timedelta(microseconds=1)).date()

        color = getEventColor(
            event,
            colors,
            defaultColor
        )

        while currentDay <= lastDay:
            eventDays.setdefault(currentDay, []).append(color)
            currentDay += timedelta(days=1)

    return eventDays


def displayMarkers(event_day, eventDays, width=0):
    #Return one dot per event, centered in width (color codes ignored)
    dayColors = eventDays.get(event_day, [])

    dots = [
        rgbColor(color) +
        "●" +
        Style.RESET_ALL
        for color in dayColors[:cp.MAX_MARKERS]
       ]

    # Show "+" when there are more events than dots
    if len(dayColors) >= cp.MAX_MARKERS:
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

def displayMonthCalendar(eventDays, year, month):

    cal = calendar.Calendar(firstweekday=calendar.MONDAY)

    print()

    print(Fore.CYAN + 
          Style.BRIGHT +
          f"{calendar.month_name[month].upper()} {year}".center(7 * cp.CELL_WIDTH))

    headers = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]

    print(Fore.WHITE +
          Style.BRIGHT +
          "".join(f"{day:^{cp.CELL_WIDTH}}" for day in headers))

    for week in cal.monthdayscalendar(year, month):
        dateLine = ""
        markerLine = ""

        for day in week:
            if day == 0:
                dateLine += " " * cp.CELL_WIDTH
                markerLine += " " * cp.CELL_WIDTH
                continue

            currentDate = date(year, month, day)

            number = f"{day:^{cp.CELL_WIDTH}}"

            if currentDate == date.today():
                number = (
                    Fore.GREEN + Style.BRIGHT +
                    number +
                    Style.RESET_ALL
                )

            dateLine += number

            markerLine += displayMarkers(
                currentDate,
                eventDays,
                width=cp.CELL_WIDTH
            )

        print(dateLine)
        print(markerLine)

# ==================================================
# WEEK CALENDAR
# ==================================================

def displayWeekcalendar(eventDays, monday):

    print()

    iso = monday.isocalendar()

    print(Fore.CYAN +
          Style.BRIGHT +
          f"WEEK {iso.week} - {iso.year}".center(70))

    print("-" * 70)

    today = date.today()

    for offset in range(7):
        current = monday + timedelta(days=offset)
        weekday = current.strftime("%a")
        dayLabel = f"{current.strftime('%d %b'):<15}"

        if current == today:
            dayLabel = (
                Fore.GREEN + Style.BRIGHT +
                dayLabel +
                Style.RESET_ALL
            )

        markers = displayMarkers(current, eventDays)

        print(f"{weekday:<5} {dayLabel} {markers}")

# ==================================================
# CALENDAR DISPLAY
# ==================================================

def displayCalendar(args, kind, start, eventDays):

    # A single day needs no calendar: the event list is enough
    if args.nocal or kind == "day":
        return

    if kind == "week":
        displayWeekcalendar(eventDays, start)

    elif kind == "month":
        displayMonthCalendar(eventDays, start.year, start.month)

    # Year view: no calendar visualization

    print()

    print(Fore.GREEN + Style.BRIGHT +
          f"TODAY: {date.today().strftime('%A, %d %B %Y')}")

# ==================================================
# EVENT LIST DISPLAY
# ==================================================

def displayEvents(events, label, colors, defaultColor, section):

    print()

    print(Fore.CYAN + 
          Style.BRIGHT +
          f"{section} - {label}")

    print("-" * 70)

    if not events:
        print(Fore.YELLOW + "No events.")
        return

    for event in events:
        start = event["start"]

        if "dateTime" in start:
            dt = dh.eventStartDatetime(event)
            eventDate = dt.strftime("%d %b")
            eventTime = dt.strftime("%H:%M")

        else:
            dt = date.fromisoformat(start["date"])
            eventDate = dt.strftime("%d %b")
            eventTime = "All day"

        title = event.get("summary", "Untitled event")

        color = getEventColor(event, colors, defaultColor)

        coloredTitle = (
            rgbColor(color) +
            title +
            Style.RESET_ALL
        )

        if event.get("_is_holiday"):
            coloredTitle = (Fore.YELLOW + 
                             Style.BRIGHT + 
                             "[HOLIDAY] " +
                             Style.RESET_ALL +
                             coloredTitle)

        print(Fore.WHITE + 
              f"{eventDate:<10}" +
              Fore.YELLOW + 
              f"{eventTime:<12}" +
              coloredTitle
        )

    print()

# ==================================================
# MAIN
# ==================================================

def main():

    args = parseArgs()

    # Clears the bash terminal and puts the calendar on top
    # os.system(
    #     "cls" if os.name == "nt" else "clear"
    # )

    print(Fore.CYAN +
          Style.BRIGHT +
          "\n       Riccardo's Google Calendar\n")

    try:
        print(Fore.WHITE +
              "Connecting to Google Calendar...")

        # Authentication
        service = getCalendarService()

        # Retrieve Google Calendar colors
        colors, defaultColor = getCalendarColors(service)

        # Fetch every event of the selected period
        kind, start, end = dh.getPeriod(args)

        calendarEvents = fetchAllCalendars(service, start, end)

        # Filter and limit only the printed list
        events, section = selectEvents(calendarEvents, args, start, end)

        # Build event markers for the selected period
        eventDays = getEventDays(calendarEvents, colors, defaultColor)

        # Display the selected calendar
        displayCalendar(args, kind, start, eventDays)

        # Display the selected events
        if not args.noeve:
            label = dh.periodLabel(kind, start)
            displayEvents(events, label, colors, defaultColor, section)

    except FileNotFoundError as error:
        print(Fore.RED +
              f"Error: {error}")
        sys.exit(1)

    except Exception:
        print(Fore.RED +
              "Something went wrong:")
        traceback.print_exc()
        sys.exit(1)

# ==================================================
# LAUNCHER
# ==================================================

if __name__ == "__main__":
    main()
