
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

def getPeriod(args):
    # Return (kind, start, end); end is exclusive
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
