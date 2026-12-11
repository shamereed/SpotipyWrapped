import spotipy
from flask import Flask, render_template, redirect, request
from spotipy import SpotifyOAuth, CacheFileHandler

import spotipy_requests
import cache_token
import os

# Authenticate spotify account
sp = cache_token.authenticate_spotify()
cache = CacheFileHandler(cache_path="/var/data/spotify_token.json")
app = Flask(__name__)


def __init__():
    app.static_folder = 'static'


# returns top items json object : top_items_sorted,
# sorted list of top items : top_items
def scrape_data(type_of_req, term):
    return spotipy_requests.getCurrentUserTopItems(sp, type_of_req, term)


def getTopGenres(term):
    return spotipy_requests.getTopGenres(sp, term)


@app.route('/')
def home():
    list1 = scrape_data('artists', 'short')
    list2 = scrape_data('artists', 'medium')
    list3 = scrape_data('artists', 'long')

    list4 = scrape_data('tracks', 'short')
    list5 = scrape_data('tracks', 'medium')
    list6 = scrape_data('tracks', 'long')

    list7 = getTopGenres('short')
    list8 = getTopGenres('medium')
    list9 = getTopGenres('long')

    return render_template('index.html', list1=list1[0],
                           list2=list2[0],
                           list3=list3[0],
                           list4=list4[0],
                           list5=list5[0],
                           list6=list6[0],
                           list7=list7,
                           list8=list8,
                           list9=list9)


@app.route('/persist')
def persistJson():
    list1 = scrape_data('artists', 'short')
    list2 = scrape_data('artists', 'medium')
    list3 = scrape_data('artists', 'long')
    list4 = scrape_data('tracks', 'short')
    list5 = scrape_data('tracks', 'medium')
    list6 = scrape_data('tracks', 'long')

    # spotipy_requests.writeResultsToJson(list1[1], 'artists', 'short')
    # spotipy_requests.writeResultsToJson(list2[1], 'artists', 'medium')
    # spotipy_requests.writeResultsToJson(list3[1], 'artists', 'long')
    # spotipy_requests.writeResultsToJson(list4[1], 'tracks', 'short')
    # spotipy_requests.writeResultsToJson(list5[1], 'tracks', 'medium')
    # spotipy_requests.writeResultsToJson(list6[1], 'tracks', 'long')

    return render_template('index.html', list1=list1[0],
                           list2=list2[0],
                           list3=list3[0],
                           list4=list4[0],
                           list5=list5[0],
                           list6=list6[0])


@app.route("/auth/login")
def login():
    auth = SpotifyOAuth(
        client_id=os.environ["CLIENT_ID"],
        client_secret=os.environ["CLIENT_SECRET"],
        redirect_uri=os.environ["REDIRECT_URI"],
        scope="user-library-read user-read-currently-playing",
        cache_handler=cache,
        open_browser=False,  # critical — no browser on server
    )
    url, _ = auth.get_authorize_url()
    return redirect(url)


@app.route("/auth/callback")
def callback():
    code = request.args.get("code")
    auth = SpotifyOAuth(
        client_id=os.environ["CLIENT_ID"],
        client_secret=os.environ["CLIENT_SECRET"],
        redirect_uri=os.environ["REDIRECT_URI"],
        scope=os.environ.get("SCOPE_CONFIG"),
        cache_handler=cache,
        open_browser=False,
    )
    token_info = auth.get_access_token(code, as_dict=True)
    # token is now persisted to /var/data/spotify_token.json
    return "Authorized! You can close this tab."


@app.route("/spotify/currently-playing")
def currently_playing():
    auth = SpotifyOAuth(
        client_id=os.environ["CLIENT_ID"],
        client_secret=os.environ["CLIENT_SECRET"],
        redirect_uri=os.environ["REDIRECT_URI"],
        scope="user-library-read user-read-currently-playing",
        cache_handler=cache,
        open_browser=False,
    )
    spot = spotipy.Spotify(auth_manager=auth)
    return spot.current_user_playing_track()


if __name__ == '__main__':
    app.run(debug=True)
