import spotipy
from flask import Flask, render_template, redirect, request, session
from spotipy import SpotifyOAuth
from secure_token_storage import SecureRedisCacheHandler
import secrets
import hmac

import spotipy_requests
import os

# Authenticate spotify account
#sp = cache_token.authenticate_spotify()
#app = Flask(__name__)

app = Flask(__name__)
app.secret_key = os.environ["TOKEN_ENCRYPTION_KEY"]

app.config.update(
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=86400 * 7
)

sp_oauth = SpotifyOAuth(
    client_id=os.environ["CLIENT_ID"],
    client_secret=os.environ["CLIENT_SECRET"],
    redirect_uri=os.environ["REDIRECT_URI"],
    scope=os.environ["CONFIG_SCOPE"],
    open_browser=False
)

def create_spotify_oauth(user_id):

    return SpotifyOAuth(
        client_id=os.environ["CLIENT_ID"],
        client_secret=os.environ["CLIENT_SECRET"],
        redirect_uri=os.environ["REDIRECT_URI"],
        scope=os.environ["CONFIG_SCOPE"],
        open_browser=False,
        cache_handler=SecureRedisCacheHandler(user_id)
    )

@app.route("/login")
def login():

    if "user_id" not in session:
        session["user_id"] = secrets.token_urlsafe(32)

    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state
    session.permanent = True

    oauth = create_spotify_oauth(session["user_id"])

    return redirect(
        oauth.get_authorize_url(state=state)
    )


@app.route("/callback")
def callback():

    returned_state = request.args.get("state")
    expected_state = session.get("oauth_state")

    if not expected_state or not returned_state:
        return "Invalid OAuth state", 400

    if not hmac.compare_digest(
        returned_state, expected_state
    ):
        return "OAuth state mismatch", 400

    if request.args.get("error"):
        return "Spotify authorization denied", 400

    code = request.args.get("code")

    if not code:
        return "Authorization code missing", 400

    user_id = session.get("user_id")

    oauth = create_spotify_oauth(user_id)

    oauth.get_access_token(
        code,
        check_cache=False
    )

    session.pop("oauth_state", None)

    return redirect("/")

def get_spotify_client():

    user_id = session.get("user_id")

    if not user_id:
        return None

    oauth = create_spotify_oauth(user_id)

    token_info = oauth.get_access_token(
        check_cache=True
    )

    if not token_info:
        return None

    return spotipy.Spotify(
        auth=token_info["access_token"]
    )

def __init__():
    app.static_folder = 'static'


# returns top items json object : top_items_sorted,
# sorted list of top items : top_items
def scrape_data(sp, type_of_req, term):
    return spotipy_requests.getCurrentUserTopItems(sp, type_of_req, term)


def getTopGenres(sp, term):
    return spotipy_requests.getTopGenres(sp, term)


@app.route('/wrapped')
def home():
    sp = get_spotify_client()
    if sp is None:
        return redirect("/login")
    list1 = scrape_data(sp, 'artists', 'short')
    list2 = scrape_data(sp, 'artists', 'medium')
    list3 = scrape_data(sp, 'artists', 'long')

    list4 = scrape_data(sp, 'tracks', 'short')
    list5 = scrape_data(sp, 'tracks', 'medium')
    list6 = scrape_data(sp, 'tracks', 'long')

    list7 = getTopGenres(sp, 'short')
    list8 = getTopGenres(sp, 'medium')
    list9 = getTopGenres(sp, 'long')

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
    sp = get_spotify_client()
    if sp is None:
        return redirect("/login")
    list1 = scrape_data(sp,'artists', 'short')
    list2 = scrape_data(sp,'artists', 'medium')
    list3 = scrape_data(sp,'artists', 'long')
    list4 = scrape_data(sp,'tracks', 'short')
    list5 = scrape_data(sp,'tracks', 'medium')
    list6 = scrape_data(sp,'tracks', 'long')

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
