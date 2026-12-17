import spotipy
from flask import Flask, render_template, redirect, request
from spotipy import SpotifyOAuth, CacheFileHandler

import spotipy_requests
import cache_token
import os

# Authenticate spotify account
#sp = cache_token.authenticate_spotify()
#app = Flask(__name__)

app = Flask(__name__)
#app.secret_key = os.environ["FLASK_SECRET_KEY"]

sp_oauth = SpotifyOAuth(
    client_id=os.environ["CLIENT_ID"],
    client_secret=os.environ["CLIENT_SECRET"],
    redirect_uri=os.environ["REDIRECT_URI"],
    scope=os.environ["CONFIG_SCOPE"],
    open_browser=False
)


@app.route("/login")
def login():
    return redirect(sp_oauth.get_authorize_url())


@app.route("/callback")
def callback():
    code = request.args.get("code")

    if not code:
        return "Spotify authorization failed", 400

    token_info = sp_oauth.get_access_token(
        code,
        check_cache=False
    )

    # Store token_info in secure, server-side,
    # per-user persistent storage.

    return "Spotify authorization successful!"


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



if __name__ == '__main__':
    app.run(debug=True)
