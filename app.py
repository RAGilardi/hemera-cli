#!/usr/bin/env python3

import sys
import traceback

import colorama

import configParams as cp
import dateHelpers as dh
from argsParser import parseArgs
from authenticate import getCalendarService
from calendarApi import getCalendarColors, fetchAllCalendars, selectEvents
from display import getEventDays, displayCalendar, displayEvents
from eventActions import runCommand
from logger import log

colorama.init(autoreset=True)

# ==================================================
# MAIN
# ==================================================

def main():

    args = parseArgs()
    log.info("Start: command=%s", args.command or "view")

    # Clears the bash terminal and puts the calendar on top
    # os.system(
    #     "cls" if os.name == "nt" else "clear"
    # )

    print(colorama.Fore.CYAN +
          colorama.Style.BRIGHT +
          f"\n       {cp.USER_NAME}'s Google Calendar\n")

    try:
        print(colorama.Fore.WHITE +
              "Connecting to Google Calendar...")

        # Authentication
        service = getCalendarService()

        # add / edit / rm commands
        if args.command:
            runCommand(service, args)
            return

        # Retrieve Google Calendar colors
        colors, defaultColor = getCalendarColors(service, args.calendar)

        # Fetch every event of the selected period
        kind, start, end = dh.getPeriod(args)

        calendarEvents = fetchAllCalendars(service, start, end, args.calendar)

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

    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        sys.exit(130)

    except FileNotFoundError as error:
        log.error("%s", error)
        print(colorama.Fore.RED +
              f"Error: {error}")
        sys.exit(1)

    except Exception:
        log.exception("Unexpected error")
        print(colorama.Fore.RED +
              "Something went wrong:")
        traceback.print_exc()
        sys.exit(1)

# ==================================================
# LAUNCHER
# ==================================================

if __name__ == "__main__":
    main()
    