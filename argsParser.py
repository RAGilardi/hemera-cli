import argparse
from datetime import date, datetime, time, timedelta
import configParams as cp
from dateHelpers import getPeriod

# ==================================================
# COMMAND LINE ARGUMENTS
# ==================================================

def parseArgs():

    parser = argparse.ArgumentParser(
        description="Personal Google Calendar terminal app"
    )

    # Options regarding the time period in exam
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

    # Arguments parsing and checks
    args = parser.parse_args()

    if args.noeve and (args.day or args.year is not None):
        parser.error("--onlycal works only with the week and month views")

    if not 1 <= args.max_events <= cp.TRUE_MAX:
        parser.error(f"--max must be between 1 and {cp.TRUE_MAX}")

    try:
        if args.week and args.week != "current" and len(args.week) != 6:
            raise ValueError

        if args.month and args.month != "current" and len(args.month) != 6:
            raise ValueError

        getPeriod(args)

    except (ValueError, OverflowError):
        parser.error("Invalid date format or value")

    return args
