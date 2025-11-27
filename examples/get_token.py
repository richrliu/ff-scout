"""Example script to obtain Yahoo Fantasy Sports OAuth token."""

from ff_scout.yahoo_auth import YahooOAuth, TOKEN_FILE


def main() -> None:
    """Run the OAuth flow to get an access token."""
    # Initialize OAuth handler
    oauth = YahooOAuth()

    # Check if we already have a valid token
    token = oauth.get_valid_token()
    if token:
        print("Already authenticated!")
        print(f"Access token: {token['access_token'][:20]}...")
        print(f"Expires in: {token.get('expires_in', 'unknown')} seconds")
        return

    # Generate authorization URL
    auth_url, state = oauth.get_authorization_url()

    print("Please visit this URL to authorize the application:")
    print(auth_url)
    print()

    # Get the authorization code from user
    code = input("Enter the authorization code: ").strip()

    # Exchange code for token
    try:
        token = oauth.fetch_token(code=code)
        print("\nAuthentication successful!")
        print(f"Access token: {token['access_token'][:20]}...")
        print(f"Refresh token: {token['refresh_token'][:20]}...")
        print(f"Expires in: {token.get('expires_in', 'unknown')} seconds")
        print(f"\nToken saved to: {TOKEN_FILE}")
    except Exception as e:
        print(f"Error obtaining token: {e}")


if __name__ == "__main__":
    main()
