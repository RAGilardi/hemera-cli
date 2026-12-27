import calendar
import unicodedata
from datetime import date, datetime, timedelta

import colorama

import configParams as cp
import dateHelpers as dh

def cleanText(text):
    # Drop control characters, such as terminal escape codes
    return "".join(c for c in text if unicodedata.category(c) != "Cc")


def getEventColor(event, colors, defaultColor):

    if event.get("_is_holiday"):
        return cp.HOLIDAY_COLOR

    colorId = event.get("colorId")

    if colorId and colorId in colors:
        return colors[colorId].get("background", defaultColor)

    return defaultColor


def rgbColor(hexColor):

    try:
        value = hexColor.lstrip("#")

        if len(value) != 6:
            return colorama.Fore.CYAN

        r = int(value[0:2], 16)
        g = int(value[2:4], 16)
        b = int(value[4:6], 16)

        return f"\033[38;2;{r};{g};{b}m"

    except (ValueError, AttributeError):

        return colorama.Fore.CYAN


def selectEvents(events, args, start, end):

    now = datetime.now().astimezone()

    if args.past:
        selected = [e for e in events if dh.eventEndDatetime(e) <= now][::-1]
        section = "PAST EVENTS"

    elif args.all or args.day:
        selected = events
        section = "ALL EVENTS"

    elif start <= date.today() < end:
        selected = [e for e in events if dh.eventEndDatetime(e) > now]
        section = "COMING EVENTS"

    else:
        selected = events
        section = "EVENTS"

    return selected[:args.max_events], section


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


def displayMarkers(eventDay, eventDays, width=0):
    #Return one dot per event, left aligned in width (color codes ignored)
    dayColors = eventDays.get(eventDay, [])

    dots = [
        rgbColor(color) +
        "●" +
        colorama.Style.RESET_ALL
        for color in dayColors[:cp.MAX_MARKERS]
       ]

    # Show "+" when there are more events than dots
    if len(dayColors) > cp.MAX_MARKERS:
        dots[-1] = "+"

    # Left aligned, so dots start exactly under the day number
    space = max(width - max(2 * len(dots) - 1, 0), 0)

    return " ".join(dots) + " " * space


def displayMonthCalendar(eventDays, year, month):

    cal = calendar.Calendar(firstweekday=calendar.MONDAY)

    print()

    print(colorama.Fore.CYAN + 
          colorama.Style.BRIGHT +
          f"{calendar.month_name[month].upper()} {year}".center(7 * cp.CELL_WIDTH))

    headers = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]

    print(colorama.Fore.WHITE +
          colorama.Style.BRIGHT +
          "".join(f"{day:<{cp.CELL_WIDTH}}" for day in headers))

    for week in cal.monthdayscalendar(year, month):
        dateLine = ""
        markerLine = ""

        for day in week:
            if day == 0:
                dateLine += " " * cp.CELL_WIDTH
                markerLine += " " * cp.CELL_WIDTH
                continue

            currentDate = date(year, month, day)

            number = f"{day:<{cp.CELL_WIDTH}}"

            if currentDate == date.today():
                number = (
                    colorama.Fore.GREEN + colorama.Style.BRIGHT +
                    number +
                    colorama.Style.RESET_ALL
                )

            dateLine += number

            markerLine += displayMarkers(
                currentDate,
                eventDays,
                width=cp.CELL_WIDTH
            )

        print(dateLine)
        print(markerLine)


def displayWeekCalendar(eventDays, monday):

    print()

    iso = monday.isocalendar()

    print(colorama.Fore.CYAN +
          colorama.Style.BRIGHT +
          f"WEEK {iso.week} - {iso.year}".center(70))

    print("-" * 70)

    today = date.today()

    for offset in range(7):
        current = monday + timedelta(days=offset)
        weekday = current.strftime("%a")
        dayLabel = f"{current.strftime('%d %b'):<15}"

        if current == today:
            dayLabel = (
                colorama.Fore.GREEN + colorama.Style.BRIGHT +
                dayLabel +
                colorama.Style.RESET_ALL
            )

        markers = displayMarkers(current, eventDays)

        print(f"{weekday:<5} {dayLabel} {markers}")


def displayCalendar(args, kind, start, eventDays):

    # A single day needs no calendar: the event list is enough
    if args.nocal or kind == "day":
        return

    if kind == "week":
        displayWeekCalendar(eventDays, start)

    elif kind == "month":
        displayMonthCalendar(eventDays, start.year, start.month)

    # Year view: no calendar visualization

    print()

    print(colorama.Fore.GREEN + colorama.Style.BRIGHT +
          f"TODAY: {date.today().strftime('%A, %d %B %Y')}")


def displayEvents(events, label, colors, defaultColor, section):

    print()

    print(colorama.Fore.CYAN + 
          colorama.Style.BRIGHT +
          f"{section} - {label}")

    print("-" * 70)

    if not events:
        print(colorama.Fore.YELLOW + "No events.")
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

        title = cleanText(event.get("summary", "Untitled event"))

        color = getEventColor(event, colors, defaultColor)

        coloredTitle = (
            rgbColor(color) +
            title +
            colorama.Style.RESET_ALL
        )

        if event.get("_is_holiday"):
            coloredTitle = (colorama.Fore.YELLOW + 
                             colorama.Style.BRIGHT + 
                             "[HOLIDAY] " +
                             colorama.Style.RESET_ALL +
                             coloredTitle)

        print(colorama.Fore.WHITE + 
              f"{eventDate:<10}" +
              colorama.Fore.YELLOW + 
              f"{eventTime:<12}" +
              coloredTitle
        )

    print()
