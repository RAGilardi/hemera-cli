from datetime import date, datetime, time, timedelta

# ==================================================
# DATE HELPERS
# ==================================================

def localDatetime(day):
    # Return date-time of the beginning (00:00) of "day" and adjust for timezone
    return datetime.combine(
        day,
        time.min
    ).astimezone()

def getOffset(value):
    # "current" is 0, "+N" / "-N" are relative to today, None is an absolute date
    if value == "current":
        return 0

    if value[:1] in ("+", "-") and value[1:].isdecimal():
        return int(value)

    return None


def getPeriod(args):
    # Return (kind, start, end); end is exclusive
    today = date.today()

    if args.day:
        offset = getOffset(args.day)

        if offset is None:
            start = datetime.strptime(args.day, "%Y%m%d").date()
        else:
            start = today + timedelta(days=offset)

        return "day", start, start + timedelta(days=1)

    if args.week:
        offset = getOffset(args.week)

        if offset is None:
            start = date.fromisocalendar(
                int(args.week[:4]), int(args.week[4:]), 1
            )
        else:
            monday = today - timedelta(days=today.weekday())
            start = monday + timedelta(weeks=offset)

        return "week", start, start + timedelta(days=7)

    if args.year is not None:
        offset = getOffset(args.year)
        year = int(args.year) if offset is None else today.year + offset
        return "year", date(year, 1, 1), date(year + 1, 1, 1)

    offset = getOffset(args.month or "current")

    if offset is None:
        start = datetime.strptime(args.month, "%Y%m").date()
    else:
        # Count in months, so that the year rolls over by itself
        months = today.year * 12 + today.month - 1 + offset
        start = date(months // 12, months % 12 + 1, 1)

    return "month", start, (start + timedelta(days=32)).replace(day=1)


def periodLabel(kind, start):

    if kind == "day":
        return start.strftime("%A, %d %B %Y").upper()

    if kind == "week":
        iso = start.isocalendar()
        return f"WEEK {iso.week} - {iso.year}"

    if kind == "month":
        return start.strftime("%B %Y").upper()

    return f"YEAR {start.year}"


def eventStartDatetime(event):

    start = event["start"]

    if "dateTime" in start:
        return datetime.fromisoformat(
            start["dateTime"].replace("Z", "+00:00")
        ).astimezone()

    eventDate = date.fromisoformat(start["date"])

    return localDatetime(eventDate)


def eventEndDatetime(event):

    end = event.get("end", {})

    if "dateTime" in end:
        return datetime.fromisoformat(
            end["dateTime"].replace("Z", "+00:00")
        ).astimezone()

    if "date" in end:
        return localDatetime(
            date.fromisoformat(end["date"])
        )

    return eventStartDatetime(event)
