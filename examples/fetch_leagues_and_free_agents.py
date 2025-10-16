"""Script to fetch user's NFL leagues and display top 300 free agents."""

from ff_scout.yahoo_api import YahooFantasyAPI


def main():
    """Fetch and display NFL leagues and free agents."""
    # Initialize API client
    api = YahooFantasyAPI()

    print("=" * 80)
    print("YAHOO FANTASY FOOTBALL LEAGUES & FREE AGENTS")
    print("=" * 80)
    print()

    # Fetch user's NFL leagues
    print("Fetching your NFL leagues...")
    try:
        leagues = api.get_user_leagues(game_key="nfl")
    except ValueError as e:
        print(f"Error: {e}")
        print("Please run 'python examples/get_token.py' first to authenticate.")
        return
    except Exception as e:
        print(f"Error fetching leagues: {e}")
        return

    if not leagues:
        print("No NFL leagues found for your account.")
        return

    print(f"Found {len(leagues)} league(s):\n")

    # Display each league
    for i, league in enumerate(leagues, 1):
        print(f"{i}. {league.name}")
        print(f"   League ID: {league.league_id}")
        print(f"   League Key: {league.league_key}")
        print(f"   Season: {league.season}")
        print(f"   Teams: {league.num_teams}")
        print(f"   URL: {league.url}")
        print()

    # Fetch free agents for each league
    for league in leagues:
        print("=" * 80)
        print(f"TOP 300 FREE AGENTS - {league.name}")
        print("=" * 80)
        print()

        try:
            print(f"Fetching free agents for {league.name}...")
            free_agents = api.get_free_agents(
                league_key=league.league_key,
                count=300,
                sort="OR",  # Sort by overall rank
            )

            if not free_agents:
                print("No free agents found in this league.")
                print()
                continue

            print(f"Found {len(free_agents)} free agents\n")

            # Display free agents in a table format
            print(
                f"{'#':<5} {'Name':<25} {'Pos':<15} {'Team':<6} {'Bye':<4} {'Status':<10}"
            )
            print("-" * 80)

            for i, player in enumerate(free_agents, 1):
                positions = ", ".join(player.positions) if player.positions else "N/A"
                team = player.team or "N/A"
                bye = str(player.bye_week) if player.bye_week else "N/A"
                status = player.status or "N/A"
                name = player.name or "Unknown"

                # Truncate long names
                if len(name) > 24:
                    name = name[:21] + "..."
                if len(positions) > 14:
                    positions = positions[:11] + "..."

                print(
                    f"{i:<5} {name:<25} {positions:<15} {team:<6} {bye:<4} {status:<10}"
                )

            print()

        except Exception as e:
            print(f"Error fetching free agents: {e}")
            print()

    print("=" * 80)
    print("DONE")
    print("=" * 80)


if __name__ == "__main__":
    main()
