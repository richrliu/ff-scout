"""Pydantic models for Yahoo Fantasy Sports API data."""

from typing import Optional
from pydantic import BaseModel, Field, field_validator


class League(BaseModel):
    """Represents a Yahoo Fantasy Sports league."""

    league_key: str
    league_id: str
    name: str
    url: str
    num_teams: int
    season: str
    game_code: Optional[str] = None

    @field_validator("num_teams", mode="before")
    @classmethod
    def convert_num_teams(cls, v: int | str | None) -> int:
        """Convert num_teams from string to int."""
        if v is None:
            return 0
        if isinstance(v, str):
            return int(v)
        return v

    class Config:
        """Pydantic config."""

        str_strip_whitespace = True


class Player(BaseModel):
    """Represents a Yahoo Fantasy Sports player."""

    player_key: str
    player_id: str
    name: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    positions: list[str] = Field(default_factory=list)
    team: Optional[str] = None
    bye_week: Optional[int] = None
    status: Optional[str] = None

    @field_validator("bye_week", mode="before")
    @classmethod
    def convert_bye_week(cls, v: int | str | None) -> int | None:
        """Convert bye_week from string to int."""
        if v is None:
            return None
        if isinstance(v, str):
            return int(v)
        return v

    class Config:
        """Pydantic config."""

        str_strip_whitespace = True
