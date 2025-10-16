"""Yahoo Fantasy Sports API client."""

from typing import Optional
from bs4 import BeautifulSoup
import requests

from ff_scout.yahoo_auth import YahooOAuth
from ff_scout.models import League, Player


BASE_URL = "https://fantasysports.yahooapis.com/fantasy/v2"


class YahooFantasyAPI:
    """Client for Yahoo Fantasy Sports API."""

    def __init__(self, oauth: Optional[YahooOAuth] = None):
        """Initialize API client.

        Args:
            oauth: YahooOAuth instance (creates new one if not provided)
        """
        self.oauth = oauth or YahooOAuth()
        self.token = None

    def _ensure_token(self) -> str:
        """Ensure we have a valid access token.

        Returns:
            Valid access token string

        Raises:
            ValueError: If no valid token and authentication needed
        """
        if not self.token:
            self.token = self.oauth.get_valid_token()

        if not self.token:
            raise ValueError(
                "No valid token available. Please run examples/get_token.py first."
            )

        return self.token["access_token"]

    def _make_request(self, endpoint: str) -> BeautifulSoup:
        """Make authenticated request to Yahoo Fantasy API.

        Args:
            endpoint: API endpoint path (e.g., "/users;use_login=1/games")

        Returns:
            BeautifulSoup object with parsed XML response

        Raises:
            requests.RequestException: If request fails
        """
        access_token = self._ensure_token()

        url = f"{BASE_URL}{endpoint}"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "User-Agent": "ff-scout/1.0",
        }

        response = requests.get(url, headers=headers)
        response.raise_for_status()

        return BeautifulSoup(response.content, "lxml-xml")

    def get_user_leagues(self, game_key: str = "nfl") -> list[League]:
        """Get all leagues for the authenticated user.

        Args:
            game_key: Game type (nfl, mlb, nba, nhl)

        Returns:
            List of League models
        """
        endpoint = f"/users;use_login=1/games;game_keys={game_key}/leagues"
        soup = self._make_request(endpoint)

        leagues = []
        for league_tag in soup.find_all("league"):
            league_data = {
                "league_key": (
                    league_tag.find("league_key").text
                    if league_tag.find("league_key")
                    else None
                ),
                "league_id": (
                    league_tag.find("league_id").text
                    if league_tag.find("league_id")
                    else None
                ),
                "name": (
                    league_tag.find("name").text if league_tag.find("name") else None
                ),
                "url": league_tag.find("url").text if league_tag.find("url") else None,
                "num_teams": (
                    league_tag.find("num_teams").text
                    if league_tag.find("num_teams")
                    else None
                ),
                "season": (
                    league_tag.find("season").text
                    if league_tag.find("season")
                    else None
                ),
            }

            # Get game code from parent game tag
            game_tag = league_tag.find_parent("game")
            if game_tag and game_tag.find("code"):
                league_data["game_code"] = game_tag.find("code").text

            leagues.append(League(**league_data))

        return leagues

    def get_free_agents(
        self,
        league_key: str,
        count: int = 300,
        position: Optional[str] = None,
        sort: str = "OR",
    ) -> list[Player]:
        """Get free agents in a league.

        Args:
            league_key: League key (format: {game_id}.l.{league_id})
            count: Number of players to retrieve (default 300)
            position: Filter by position (QB, RB, WR, TE, K, DEF, etc.)
            sort: Sort option - OR (overall rank), AR (actual rank), PTS (points)

        Returns:
            List of Player models
        """
        # Build endpoint with filters
        filters = [f"status=FA", f"sort={sort}", f"count={count}"]
        if position:
            filters.append(f"position={position}")

        endpoint = f"/league/{league_key}/players;{';'.join(filters)}"
        soup = self._make_request(endpoint)

        players = []
        for player_tag in soup.find_all("player"):
            # Extract name components
            name_tag = player_tag.find("name")
            full_name = (
                name_tag.find("full").text
                if name_tag and name_tag.find("full")
                else None
            )
            first_name = (
                name_tag.find("first").text
                if name_tag and name_tag.find("first")
                else None
            )
            last_name = (
                name_tag.find("last").text
                if name_tag and name_tag.find("last")
                else None
            )

            # Extract eligible positions
            positions = []
            eligible_positions = player_tag.find("eligible_positions")
            if eligible_positions:
                positions = [
                    pos.text for pos in eligible_positions.find_all("position")
                ]

            # Extract bye week
            bye_weeks = player_tag.find("bye_weeks")
            bye_week = None
            if bye_weeks and bye_weeks.find("week"):
                bye_week = bye_weeks.find("week").text

            player_data = {
                "player_key": (
                    player_tag.find("player_key").text
                    if player_tag.find("player_key")
                    else None
                ),
                "player_id": (
                    player_tag.find("player_id").text
                    if player_tag.find("player_id")
                    else None
                ),
                "name": full_name,
                "first_name": first_name,
                "last_name": last_name,
                "positions": positions,
                "team": (
                    player_tag.find("editorial_team_abbr").text
                    if player_tag.find("editorial_team_abbr")
                    else None
                ),
                "bye_week": bye_week,
                "status": (
                    player_tag.find("status").text
                    if player_tag.find("status")
                    else None
                ),
            }

            players.append(Player(**player_data))

        return players
