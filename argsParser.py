import argparse
import sys
from datetime import date, datetime, timedelta
import configParams as cp
from dateHelpers import getOffset, getPeriod

# ==================================================
# COMMAND LINE ARGUMENTS (separated by type)
# ==================================================

def parseDate(value):
    # YYYYMMDD, or +N / -N days from today
    offset = getOffset(value)

    if offset is None:
        return datetime.strptime(value, "%Y%m%d").date()

    return date.today() + timedelta(days=offset)


def parseTime(value):
    return datetime.strptime(value, "%H:%M").time()


def resolveCalendar(value):
    # An alias from configParams, or a calendar ID as it is
    return cp.CALENDAR_ALIASES.get(value, value)


def addCalendarOption(parser):
    parser.add_argument(
        "--calendar",
        type=resolveCalendar,
        default=cp.DEFAULT_CALENDAR,
        metavar="NAME_OR_ID",
        help="Calendar alias or ID (default: your primary calendar)"
    )


def parseCommand():
    # add / edit / rm have their own parser
    parser = argparse.ArgumentParser(prog="hemera")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="Add an event")
    add.add_argument("name")
    add.add_argument("--date", type=parseDate, default=date.today(), metavar="YYYYMMDD",
                     help="Also +N / -N from today (default: today)")

    edit = commands.add_parser("edit", help="Edit an event of a day")
    edit.add_argument("--name")
    edit.add_argument("--date", type=parseDate, metavar="YYYYMMDD", help="New date (YYYYMMDD or +N / -N from today)")

    rm = commands.add_parser("rm", help="Remove an event of a day")

    for sub in (edit, rm):
        sub.add_argument("day", nargs="?", type=parseDate, default=date.today(),
                         metavar="YYYYMMDD", help="Day of the event, also +N / -N (default: today)")

    for sub in (add, edit):
        sub.add_argument("--start", type=parseTime, metavar="HH:MM")
        sub.add_argument("--end", type=parseTime, metavar="HH:MM")
        sub.add_argument("--allday", action="store_true")
        sub.add_argument("--notes")
        sub.add_argument("--place")

    for sub in (add, edit, rm):
        addCalendarOption(sub)

    args = parser.parse_args()

    if args.command != "rm":
        if args.allday and (args.start or args.end):
            parser.error("--allday cannot be used with --start or --end")

    if args.command == "add" and args.end and not args.start:
        parser.error("--end needs --start")

    if args.command == "edit":
        changes = (args.name, args.date, args.start, args.end, args.notes, args.place)
        if not args.allday and all(value is None for value in changes):
            parser.error("nothing to change")

    return args


def parseView():
    # Parsing --options for view
    parser = argparse.ArgumentParser(
        description="Personal Google Calendar terminal app",
        epilog="Commands: add, edit, rm (e.g. hemera add --help)"
    )

    # Options regarding the time period in exam
    period = parser.add_mutually_exclusive_group()

    period.add_argument(
        "--day",
        nargs="?",
        const="current",
        metavar="YYYYMMDD",
        help="Display a specific day (default: today), also +N / -N"
    )

    period.add_argument(
        "--week",
        nargs="?",
        const="current",
        metavar="YYYYWW",
        help="Display a specific ISO week (default: current week), also +N / -N"
    )

    period.add_argument(
        "--month",
        nargs="?",
        const="current",
        metavar="YYYYMM",
        help="Display a specific month (default: current month), also +N / -N"
    )

    period.add_argument(
        "--year",
        nargs="?",
        const="current",
        metavar="YYYY",
        help="Display a specific year (default: current year), also +N / -N"
    )

    # Options regarding the results selection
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
        default=cp.DEFAULT_MAX,
        help="Maximum number of events to display (default: 10)"
    )

    # Options regarding graphical output (calendar and list)
    gfxOut = parser.add_mutually_exclusive_group()

    gfxOut.add_argument(
        "--nocal",
        action="store_true",
        help="Hide calendar visualization and display only events as a list"
    )

    gfxOut.add_argument(
        "--noeve",
        action="store_true",
        help="Hide events list and only show the calendar for the selected period"
    )

    addCalendarOption(parser)

    # Arguments parsing and checks
    args = parser.parse_args()
    args.command = None

    if args.noeve and (args.day or args.year is not None):
        parser.error("--noeve works only with the week and month views")

    if not 1 <= args.max_events <= cp.TRUE_MAX:
        parser.error(f"--max must be between 1 and {cp.TRUE_MAX}")

    try:
        if args.week and getOffset(args.week) is None and len(args.week) != 6:
            raise ValueError

        if args.month and getOffset(args.month) is None and len(args.month) != 6:
            raise ValueError

        if args.year and getOffset(args.year) is None and len(args.year) != 4:
            raise ValueError

        getPeriod(args)

    except (ValueError, OverflowError):
        parser.error("Invalid date format or value")

    return args


def parseArgs():
    # A leading add / edit / rm selects the command parser
    if len(sys.argv) > 1 and sys.argv[1] in ("add", "edit", "rm"):
        return parseCommand()

    return parseView()
