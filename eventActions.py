import sys
from datetime import datetime, timedelta

import dateHelpers as dh
from calendarApi import fetchEvents
from display import cleanText
from logger import log

# ==================================================
# ADD / EDIT / REMOVE EVENTS (on the selected calendar)
# ==================================================

def timedField(moment):
    # "date": None clears the all-day value when patching
    return {"dateTime": moment.astimezone().isoformat(), "date": None}


def allDayField(day):
    return {"date": day.isoformat(), "dateTime": None, "timeZone": None}


def addEvent(service, args):
    body = {"summary": args.name}

    if args.start:
        start = datetime.combine(args.date, args.start)
        end = (datetime.combine(args.date, args.end) if args.end
               else start + timedelta(hours=1))

        if end <= start:
            sys.exit("The end time must be after the start time.")

        body["start"] = timedField(start)
        body["end"] = timedField(end)

    else:
        # Google end dates are exclusive
        body["start"] = allDayField(args.date)
        body["end"] = allDayField(args.date + timedelta(days=1))

    if args.notes:
        body["description"] = args.notes

    if args.place:
        body["location"] = args.place

    service.events().insert(calendarId=args.calendar, body=body).execute()
    log.info("Event added")
    print(f"Added: {args.name}")


def pickEvent(service, day, calendarId):
    events = fetchEvents(service, day, day + timedelta(days=1), calendarId)

    if not events:
        print("No events on that day.")
        return None

    for number, event in enumerate(events, 1):
        when = ("All day" if "date" in event["start"]
                else dh.eventStartDatetime(event).strftime("%H:%M"))
        repeat = " (recurring)" if "recurringEventId" in event else ""
        print(f"{number:>3}. {when:<8} {cleanText(event.get('summary', 'Untitled event'))}{repeat}")

    choice = input("Event number (Enter to cancel): ").strip()

    if choice.isdecimal() and 1 <= int(choice) <= len(events):
        return events[int(choice) - 1]

    print("Cancelled.")
    return None


def confirm(action, event):
    note = " (this occurrence only)" if "recurringEventId" in event else ""
    title = cleanText(event.get("summary", "Untitled event"))
    return input(f"{action} '{title}'{note}? [y/N] ").strip().lower() == "y"


def newTimes(event, args):
    # Keep the current values and duration for what is not passed
    start = dh.eventStartDatetime(event)
    end = dh.eventEndDatetime(event)
    wasAllDay = "date" in event["start"]
    day = args.date or start.date()
    span = end.date() - start.date()

    if args.allday or (wasAllDay and not args.start and not args.end):
        length = span if wasAllDay else timedelta(days=1)
        return allDayField(day), allDayField(day + length)

    if wasAllDay and not args.start:
        sys.exit("--start is required to give a time to an all-day event.")

    newStart = datetime.combine(day, args.start or start.time())

    if args.end:
        endDay = day if wasAllDay else day + span
        newEnd = datetime.combine(endDay, args.end)
    else:
        newEnd = newStart + (timedelta(hours=1) if wasAllDay else end - start)

    if newEnd <= newStart:
        sys.exit("The end time must be after the start time.")

    return timedField(newStart), timedField(newEnd)


def editEvent(service, args):
    event = pickEvent(service, args.day, args.calendar)

    if not event:
        return

    body = {}

    if args.name is not None:
        body["summary"] = args.name

    # An empty string clears notes or place
    if args.notes is not None:
        body["description"] = args.notes

    if args.place is not None:
        body["location"] = args.place

    if args.date or args.start or args.end or args.allday:
        body["start"], body["end"] = newTimes(event, args)

    if not confirm("Edit", event):
        print("Cancelled.")
        return

    service.events().patch(
        calendarId=args.calendar, eventId=event["id"], body=body
    ).execute()
    log.info("Event updated")
    print("Event updated.")


def removeEvent(service, args):
    event = pickEvent(service, args.day, args.calendar)

    if not event:
        return

    if not confirm("Remove", event):
        print("Cancelled.")
        return

    service.events().delete(calendarId=args.calendar, eventId=event["id"]).execute()
    log.info("Event removed")
    print("Event removed.")


def runCommand(service, args):
    actions = {"add": addEvent, "edit": editEvent, "rm": removeEvent}
    actions[args.command](service, args)
