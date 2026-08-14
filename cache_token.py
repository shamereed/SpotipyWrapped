import configparser
import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth


# -----------------------------------
# Configuration
# -----------------------------------

config = configparser.ConfigParser()

config_file_path = os.path.join(
    os.path.dirname(__file__),
    "config.cfg"
)

config.read(config_file_path)


CLIENT_ID_CONFIG = config.get("api_keys", "client_id")
CLIENT_SECRET_CONFIG = config.get("api_keys", "client_secret")
REDIRECT_URI_CONFIG = config.get("api_keys", "redirect_uri")

SCOPE_CONFIG = "user-library-read user-top-read"

TOKEN_CACHE_PATH = os.path.join(
    os.path.dirname(__file__),
    ".spotify_cache"
)


# -----------------------------------
# Spotify Authentication
# -----------------------------------

def authenticate_spotify():

    sp_oauth = SpotifyOAuth(
        client_id=CLIENT_ID_CONFIG,
        client_secret=CLIENT_SECRET_CONFIG,
        redirect_uri=REDIRECT_URI_CONFIG,
        scope=SCOPE_CONFIG,
        cache_path=TOKEN_CACHE_PATH,
        open_browser=True
    )

    token_info = sp_oauth.get_cached_token()

    if token_info:
        print("Using cached Spotify token.")

        if sp_oauth.is_token_expired(token_info):
            print("Access token expired. Refreshing...")

            token_info = sp_oauth.refresh_access_token(
                token_info["refresh_token"]
            )

            print("Spotify token refreshed.")

    else:
        print("No cached Spotify token found.")
        print("Starting Spotify authorization...")

        token_info = sp_oauth.get_access_token(
            as_dict=True,
            check_cache=True
        )

    return spotipy.Spotify(
        auth=token_info["access_token"]
    )


# -----------------------------------
# Test
# -----------------------------------

if __name__ == "__main__":

    sp = authenticate_spotify()

    user = sp.current_user()

    print("Authenticated successfully!")
    print("Spotify user:", user["display_name"])