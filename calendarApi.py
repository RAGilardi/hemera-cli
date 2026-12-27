from datetime import date, datetime, timedelta

import colorama

import configParams as cp
import dateHelpers as dh
from cache import cached
from logger import log


def getCalendarColors(service, calendarId):

    def fetch():
        palette = service.colors().get().execute()
        info = service.calendarList().get(calendarId=calendarId).execute()
        return [palette.get("event", {}), info.get("backgroundColor", cp.DEFAULT_COLOR)]

    try:
        return cached(f"colors|{calendarId}", cp.COLORS_CACHE_DAYS, fetch)

    except Exception as error:
        log.warning("Could not retrieve colors: %s", error)
        print(colorama.Fore.YELLOW +
              f"Warning: Could not retrieve colors: {error}")
        return {}, cp.DEFAULT_COLOR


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


def fetchHolidays(service, start, end, calendarId):
    # Holidays are cached one whole year at a time
    events = []

    for year in range(start.year, (end - timedelta(days=1)).year + 1):
        events += cached(
            f"holidays|{calendarId}|{year}",
            cp.HOLIDAYS_CACHE_DAYS,
            lambda: fetchEvents(service, date(year, 1, 1), date(year + 1, 1, 1), calendarId)
        )

    # Keep only the ones inside the selected period
    return [
        e for e in events
        if dh.eventStartDatetime(e) < dh.localDatetime(end)
        and dh.eventEndDatetime(e) > dh.localDatetime(start)
    ]


def fetchAllCalendars(service, start, end, calendarId):

    events = fetchEvents(service, start, end, calendarId)

    for holidayId in cp.HOLIDAY_CALENDARS:
        try:
            holidays = fetchHolidays(service, start, end, holidayId)

        except Exception as error:
            log.warning("Could not load holiday calendar %s: %s", holidayId, error)
            print(colorama.Fore.YELLOW +
                  f"\nWarning: Could not load holiday calendar "
                  f"{holidayId}: {error}")
            continue

        for event in holidays:
            event["_is_holiday"] = True

        events.extend(holidays)

    return sorted(events, key=dh.eventStartDatetime)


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
