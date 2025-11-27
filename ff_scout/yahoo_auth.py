"""Yahoo Fantasy Sports OAuth 2.0 authentication module."""

import json
import os
from pathlib import Path
from typing import Any, Optional, cast

from dotenv import load_dotenv
from requests_oauthlib import OAuth2Session

load_dotenv()

# Yahoo OAuth endpoints
AUTHORIZATION_BASE_URL = "https://api.login.yahoo.com/oauth2/request_auth"
TOKEN_URL = "https://api.login.yahoo.com/oauth2/get_token"

# Load credentials from environment
CLIENT_ID = os.getenv("YAHOO_CLIENT_ID")
CLIENT_SECRET = os.getenv("YAHOO_CLIENT_SECRET")
REDIRECT_URI = os.getenv(
    "YAHOO_REDIRECT_URI", "oob"
)  # "oob" for out-of-band (manual code entry)

# Token storage path
TOKEN_FILE = Path(__file__).parent.parent / "data" / "yahoo_fantasy_token.json"


class YahooOAuth:
    """Handles OAuth 2.0 authentication for Yahoo Fantasy Sports API."""

    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        redirect_uri: Optional[str] = None,
    ):
        """Initialize OAuth handler with credentials.

        Args:
            client_id: Yahoo application client ID (defaults to env var)
            client_secret: Yahoo application client secret (defaults to env var)
            redirect_uri: OAuth redirect URI (defaults to env var or 'oob')
        """
        self.client_id = client_id or CLIENT_ID
        self.client_secret = client_secret or CLIENT_SECRET
        self.redirect_uri = redirect_uri or REDIRECT_URI

        if not self.client_id or not self.client_secret:
            raise ValueError(
                "Client ID and secret must be provided or set in environment variables"
            )

    def get_authorization_url(self) -> tuple[str, str]:
        """Generate the authorization URL for user consent.

        Returns:
            Tuple of (authorization_url, state) where state is used for CSRF protection
        """
        oauth = OAuth2Session(self.client_id, redirect_uri=self.redirect_uri)
        authorization_url, state = oauth.authorization_url(AUTHORIZATION_BASE_URL)
        return authorization_url, state

    def fetch_token(
        self, authorization_response: Optional[str] = None, code: Optional[str] = None
    ) -> dict:
        """Exchange authorization code for access token.

        Args:
            authorization_response: Full callback URL (if using web redirect)
            code: Authorization code (if using out-of-band flow)

        Returns:
            Dictionary containing access_token, refresh_token, expires_in, etc.
        """
        oauth = OAuth2Session(self.client_id, redirect_uri=self.redirect_uri)

        token = oauth.fetch_token(
            TOKEN_URL,
            authorization_response=authorization_response,
            code=code,
            client_secret=self.client_secret,
        )

        self.save_token(token)
        return token

    def refresh_token(self, refresh_token: Optional[str] = None) -> dict:
        """Refresh an expired access token.

        Args:
            refresh_token: The refresh token (defaults to loading from saved token)

        Returns:
            Dictionary containing new access_token, refresh_token, etc.
        """
        if not refresh_token:
            saved_token = self.load_token()
            if not saved_token or "refresh_token" not in saved_token:
                raise ValueError("No refresh token available. Please re-authenticate.")
            refresh_token = saved_token["refresh_token"]

        oauth = OAuth2Session(self.client_id)
        token = oauth.refresh_token(
            TOKEN_URL,
            refresh_token=refresh_token,
            client_id=self.client_id,
            client_secret=self.client_secret,
        )

        self.save_token(token)
        return token

    def save_token(self, token: dict, token_file: Path = TOKEN_FILE) -> None:
        """Save token to file.

        Args:
            token: Token dictionary to save
            token_file: Path to save token (defaults to data/yahoo_fantasy_token.json)
        """
        # Create data directory if it doesn't exist
        token_file.parent.mkdir(parents=True, exist_ok=True)

        with open(token_file, "w") as f:
            json.dump(token, f, indent=2)
        os.chmod(token_file, 0o600)  # Restrict permissions

    def load_token(self, token_file: Path = TOKEN_FILE) -> Optional[dict[Any, Any]]:
        """Load token from file.

        Args:
            token_file: Path to load token from

        Returns:
            Token dictionary or None if file doesn't exist
        """
        if not token_file.exists():
            return None

        with open(token_file) as f:
            return cast(dict[Any, Any], json.load(f))

    def get_valid_token(self) -> Optional[dict]:
        """Get a valid access token, refreshing if necessary.

        Returns:
            Valid token dictionary or None if authentication needed
        """
        token = self.load_token()

        if not token:
            return None

        # Check if token is expired (with 60 second buffer)
        import time

        if "expires_at" in token and token["expires_at"] < time.time() + 60:
            try:
                token = self.refresh_token()
            except Exception:
                return None

        return token
