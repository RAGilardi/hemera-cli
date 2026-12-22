# hemera-cli - Google Calendar Simple CLI Application

A simple Python terminal application that connects to Google Calendar, displays your events in a colored calendar, allow event editing addition and removal between different calendars, and helps reduce distractions while you work.

## Features

- Monthly (default) and weekly calendar views
- Single day and whole year views, shown as event lists
- One colored dot per event, using Google Calendar colors (up to 4 per day in the monthly view, then `+`)
- Today highlighted in the calendar
- Public holidays (Italian holidays by default)
- Upcoming events, sorted from nearest to furthest
- Past events, sorted from newest to oldest
- Configurable maximum number of listed events
- Read-only access to Google Calendar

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
4. Configure the OAuth consent screen.
5. Create an OAuth Client ID (Desktop application).
6. Download the JSON credentials file.
7. Rename it to `.credentials.json` and place it in the project directory.

The first time you run the application, your browser will open so you can authorize access to your Google Calendar.

After authorization, a `.token.json` file is generated automatically and reused on subsequent launches.

**Note:** If your OAuth application is in Testing mode, your Google account must be added as a test user. The authorization expires every seven days; when it does, the browser opens again so you can log in.

## Usage

Show the current month with its upcoming events:

```bash
python3 app.py
```

### Period options

Use at most one. Without a value, each option refers to the current period.

| Option | Description |
|---|---|
| `--day [YYYYMMDD]` | A single day |
| `--week [YYYYWW]` | An ISO week |
| `--month [YYYYMM]` | A month (default) |
| `--year [YYYY]` | A whole year |

### Other options

| Option | Description |
|---|---|
| `--past` | Only past events of the selected period, newest first |
| `--all` | All events of the selected period, in chronological order |
| `--max NUMBER` | Maximum number of listed events, 1-100 (default: 10) |
| `--nocal` | Hide the calendar and show only the event list |

`--past` and `--all` cannot be combined. Without them, a current period lists upcoming events, while any other period lists all its events.

`--max` limits only the list: the calendar always shows the whole period.

### Examples

```bash
# Upcoming events this month
python3 app.py

# Upcoming events this week
python3 app.py --week

# Past events this month
python3 app.py --past

# Last 20 past events this year
python3 app.py --year --past --max 20

# A specific day
python3 app.py --day 20261023

# ISO week 1 of 2027
python3 app.py --week 202701

# All events of October 2026, list only
python3 app.py --month 202610 --nocal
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
hemera --past --max 20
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

You can customize a few things by editing `app.py`. Between others:

- The title with your name, in the `main()` function
- `DEFAULT_MAX`: default number of listed events
- `HOLIDAY_CALENDARS`: which holiday calendars to load
- `MAX_MARKERS` and `CELL_WIDTH`: dots per day and column width (if you raise the first, raise the second too)

I'd also suggest taking a look at the source code, especially the commented-out lines. You might find features you'd like to enable by removing the `#`. Their purpose is usually explained in a comment just above them.

## Project Structure

```text
hemera-cli/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .credentials.json   # you add this
└── .token.json         # generated on first run
```

## Privacy & Security

This application uses the read-only Google Calendar API scope.

Your credentials and authorization tokens are stored on your local machine.

Never share or commit `.credentials.json` or `.token.json`.

## Contributing, Feature Requests & Bug Reports

The code is open source and free to use and modify. Feel free to create a branch or fork the repository and propose changes via a Pull Request. Adding comments to explain your changes is always appreciated!

If you don't have the time or resources to contribute directly, feel free to use the **Issues** section of the GitHub repository to report bugs or suggest new features.

## License

MIT License
