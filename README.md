# hemera-cli - Google Calendar Simple CLI Application

A simple Python terminal application that connects to Google Calendar, displays your events in a colored calendar, lets you add, edit and remove events, and helps reduce distractions while you work.

Hemera is the ancient greek work for "day" and in Teogony was represented as the son of Erebus (darkness) and Nyx (night). This is just because "gcal-cli" sounded boring.

## Features

- Monthly (default) and weekly calendar views
- Single day and whole year views, shown as event lists
- Up to 3 colored dots per day, one per event, using Google Calendar colors (`+` when there are more)
- Today highlighted in the calendar
- Public holidays (Italian holidays by default)
- Upcoming events, sorted from nearest to furthest
- Past events, sorted from newest to oldest
- Configurable maximum number of listed events
- Add, edit and remove events in your primary calendar, or another one with `--calendar`

## Requirements

- Python 3.9+
- A terminal with 24-bit (truecolor) support, at least 70 columns wide
- A Google account
- Google Calendar API enabled in Google Cloud Console

## Installation

Clone the repository:

```bash
git clone git@github.com:RAGilardi/hemera-cli.git
cd hemera-cli
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Google Calendar Setup

The application uses Google OAuth 2.0 to access your calendar.

1. Open [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project.
3. Enable the Google Calendar API.
4. Configure the OAuth consent screen, with the scopes `calendar.readonly` and `calendar.events`.
5. Create an OAuth Client ID (Desktop application).
6. Download the JSON credentials file.
7. Rename it to `.credentials.json` and place it in the project directory.

The first time you run the application, your browser will open so you can authorize access to your Google Calendar. A `.token.json` file is then generated and reused on subsequent launches.

**Upgrading from the read-only version?** Delete `.token.json` and log in again.

**Note:** If your OAuth application is in Testing mode, your Google account must be added as a test user. The authorization expires every seven days; when it does, the browser opens again so you can log in.

## Usage

Show the current month with its upcoming events:

```bash
python3 app.py
```

### Period options

Use at most one. Without a value, each option refers to the current period. `+N` and `-N` move N days, weeks, months or years from the current one.

| Option | Description |
|---|---|
| `--day [YYYYMMDD]` | A single day, with all its events |
| `--week [YYYYWW]` | An ISO week |
| `--month [YYYYMM]` | A month (default) |
| `--year [YYYY]` | A whole year |

### Other options

| Option | Description |
|---|---|
| `--past` | Only past events of the selected period, newest first |
| `--all` | All events of the selected period, in chronological order |
| `--max NUMBER` | Maximum number of listed events, 1-100 (default: 10) |
| `--calendar NAME_OR_ID` | Use another calendar (alias or ID), also with `add`, `edit` and `rm` |
| `--nocal` | Hide the calendar and show only the event list |
| `--noeve` | Hide the event list and show only the calendar (week and month) |

`--past` cannot be combined with `--all`, nor `--nocal` with `--noeve`. Without `--past` or `--all`, the current week, month or year lists upcoming events, while a day or any other period lists all its events.

`--max` limits only the list: the calendar always shows the whole period.

### Add, edit and remove

| Command | Description |
|---|---|
| `add NAME [--date YYYYMMDD]` | Add an event (default date: today) |
| `edit [YYYYMMDD]` | Edit an event of that day (default: today) |
| `rm [YYYYMMDD]` | Remove an event of that day (default: today) |

`add` and `edit` accept `--start HH:MM`, `--end HH:MM`, `--allday`, `--notes TEXT` and `--place TEXT`; `edit` also accepts `--name` and `--date`.

- Every date in these commands also accepts `+N` / `-N` days from today, for example `add "Lunch" --date +1` or `rm -1`.
- Without `--start`, a new event lasts all day. Without `--end`, a new timed event lasts one hour.
- `edit` and `rm` show a numbered list and ask for confirmation.
- Recurring events: only the selected occurrence is changed.
- Holidays cannot be changed, and `add` does not support events that cross midnight.

### Examples

```bash
python3 app.py --week
python3 app.py --year --past --max 20
python3 app.py --day 20261023
python3 app.py --day -2        # the day before yesterday
python3 app.py --week +1       # next week
python3 app.py --month 202610 --nocal
python3 app.py add "Dentist" --date 20261230 --start 09:30
python3 app.py edit 20261230 --start 11:00
python3 app.py rm 20261230
```

## Running it from anywhere

### Bash alias (optional, but cool)

Add an alias to your `~/.bashrc` (or `~/.zshrc`):

```bash
alias hemera='python3 /path/to/hemera-cli/app.py'
```

Replace `/path/to/hemera-cli/` with the actual path to your project directory, then reload your shell configuration:

```bash
source ~/.bashrc   # or: source ~/.zshrc
```

You can now launch Hemera from any directory:

```bash
hemera
hemera --week
hemera add "Lunch" --start 13:00
```

### Executing the file directly

The first line of `app.py` (`#!/usr/bin/env python3`) tells the system to run it with the `python3` found in your `PATH`. Change it if your setup is different.

To run it without typing `python3`, make it executable:

```bash
chmod +x app.py
./app.py
```

As an alternative to the alias, you can link it into a directory in your `PATH` (run this from the project directory):

```bash
mkdir -p ~/.local/bin
ln -s "$(pwd)/app.py" ~/.local/bin/hemera
```

## Personalization

Settings (including `USER_NAME`, the name in the title) are in `configParams.py`, among others:

- `DEFAULT_MAX`: default number of listed events
- `DEFAULT_CALENDAR` and `CALENDAR_ALIASES`: calendar used by default, and short names for `--calendar`
- `HOLIDAY_CALENDARS`: which holiday calendars to load
- `MAX_MARKERS` and `CELL_WIDTH`: dots per day and column width (if you raise the first, raise the second too)

I'd also suggest taking a look at the source code, especially the commented-out lines. You might find features you'd like to enable by removing the `#`. Their purpose is usually explained in a comment just above them.

## Cache and Logs

Colors are cached for 7 days and holidays for 30 in `.cache.json`: delete it to refresh them. Errors and main actions are written to `hemera.log`, without event titles. Both stay small: the cache keeps at most 12 entries (`CACHE_MAX_ENTRIES`), and the log rotates at about 100 KB, keeping one old copy (`hemera.log.1`). Add `.cache.json` and `hemera.log*` to `.gitignore`.

## Project Structure

```text
hemera-cli/
├── app.py              # entry point
├── argsParser.py       # command line arguments
├── authenticate.py     # Google login
├── cache.py            # colors and holidays cache
├── calendarApi.py      # reading events
├── configParams.py     # settings
├── dateHelpers.py      # dates and periods
├── display.py          # calendar and event list
├── eventActions.py     # add, edit, remove
├── logger.py           # log file
├── requirements.txt
├── README.md           # YOU ARE HERE
├── .gitignore
├── .credentials.json   # you add this
├── .token.json         # generated on first run
├── .cache.json         # generated
└── hemera.log          # generated
└── LICENSE
```

## Privacy & Security

The application can read your calendars and create, change and delete events (`calendar.readonly` and `calendar.events` scopes).

Your credentials and authorization tokens are stored on your local machine.

Never share or commit `.credentials.json` or `.token.json`.

## Contributing, Feature Requests & Bug Reports

The code is open source and free to use and modify. Feel free to create a branch or fork the repository and propose changes via a Pull Request. Adding comments to explain your changes is always appreciated!

If you don't have the time or resources to contribute directly, feel free to use the **Issues** section of the GitHub repository to report bugs or suggest new features.

## License

MIT License
