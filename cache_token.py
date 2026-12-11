import configparser
import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from spotipy.cache_handler import CacheFileHandler
from flask import request

# -----------------------------------
# Configuration
# -----------------------------------

config = configparser.ConfigParser()

config_file_path = os.path.join(
    os.path.dirname(__file__),
    "config.cfg"
)

config.read(config_file_path)

CLIENT_ID = os.environ.get("CLIENT_ID")
CLIENT_SECRET = os.environ.get("CLIENT_SECRET")
REDIRECT_URI = os.environ.get("REDIRECT_URI")

SCOPE_CONFIG = os.environ.get("SCOPE_CONFIG")

TOKEN_CACHE_PATH = os.path.join(
    os.path.dirname(__file__),
    ".spotify_cache"
)
cache = CacheFileHandler(cache_path="/var/data/spotify_token.json")


# -----------------------------------
# Spotify Authentication
# -----------------------------------

def authenticate_spotify():
    code = request.args.get("code")
    sp_oauth = SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope=SCOPE_CONFIG,
        cache_handler=cache,
        # cache_path=TOKEN_CACHE_PATH,
        open_browser=False
    )

    token_info = sp_oauth.get_access_token()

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
