from colorama import Fore
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.exceptions import RefreshError

import configParams as cp
from logger import log

# ==================================================
# AUTHENTICATION
# ==================================================

def authenticate():

    # Check that Google OAuth credentials exist
    if not cp.CREDENTIALS_FILE.exists():
        raise FileNotFoundError(
            "Google OAuth credentials not found!\n"
            "Download your OAuth client JSON from "
            "Google Cloud Console and save it as "
            ".credentials.json"
        )

    # Load existing token
    if cp.TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(cp.TOKEN_FILE),
            cp.SCOPES
        )

        # Existing credentials are still valid
        if creds.valid:
            return creds

        # Refresh expired access token
        if creds.expired and creds.refresh_token:
            try:
                # Imported here: slow to load, rarely needed
                from google.auth.transport.requests import Request
                creds.refresh(Request())
                cp.TOKEN_FILE.write_text(creds.to_json())
                return creds

            except RefreshError:
                log.warning("Token refresh failed, new login needed")
                print(Fore.YELLOW +
                    "Token no longer valid, please log in again.")

    # Start a new OAuth authentication flow
    from google_auth_oauthlib.flow import InstalledAppFlow
    flow = InstalledAppFlow.from_client_secrets_file(
        str(cp.CREDENTIALS_FILE),
        cp.SCOPES
    )

    creds = flow.run_local_server(port=0)

    # Save newly generated token, readable only by you
    cp.TOKEN_FILE.touch(mode=0o600)
    cp.TOKEN_FILE.write_text(creds.to_json())
    log.info("New login completed")

    return creds

def getCalendarService():

    return build(
        "calendar",
        "v3",
        credentials=authenticate(),
        cache_discovery=False
    )
