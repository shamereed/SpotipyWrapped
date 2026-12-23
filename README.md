# Spotipy Wrapped

A small Flask web app that signs in to Spotify and compares your most-listened-to artists, tracks, and genres across three listening-history windows. It uses Spotify's Web API through [Spotipy](https://spotipy.readthedocs.io/).

## What it shows

After you authorize Spotify, the home page displays:

- **Top artists** — up to 50 artists for each time range.
- **Top tracks** — up to 50 tracks for each time range, with the artist and album release year.
- **Top genres** — genre labels gathered from your top 25 artists in each time range.

The time ranges are Spotify's `short_term` (approximately the last 4 weeks), `medium_term` (approximately the last 6 months), and `long_term` (approximately the last year). Spotify determines these ranges and the results depend on your listening history.

For example, the page compares lists such as:

| Section | Short term | Medium term | Long term |
| --- | --- | --- | --- |
| Artists | Recent favorites | Artists you return to | Longer-term favorites |
| Tracks | Recently played favorites | Tracks from recent months | Longer-term favorites |
| Genres | Genres among recent top artists | Genres among medium-range top artists | Genres among long-range top artists |

## Requirements

- Python 3.14.10 (the version recorded in `.python-version`; a compatible Python version may also work)
- A [Spotify account](https://www.spotify.com/)
- A Spotify app created in the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
- Redis, running locally or reachable through a Redis URL

## Run locally

### 1. Get the code and create a virtual environment

```bash
git clone https://github.com/shamereed/SpotipyWrapped.git
cd SpotipyWrapped
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Start Redis

If Redis is installed locally, start its server and leave it running. Alternatively, with Docker:

```bash
docker run --name spotipywrapped-redis -p 6379:6379 -d redis:7-alpine
```

The app's default local Redis URL is `redis://localhost:6379/0`. If Redis is elsewhere, set `REDIS_URL` to the URL for that instance.

### 3. Create a Spotify app and set its redirect URI

In the Spotify Developer Dashboard, create an app and add this exact Redirect URI:

```text
http://localhost:5000/callback
```

Copy the app's **Client ID** and **Client secret**. The redirect URI in the environment must exactly match the URI registered in the dashboard.

### 4. Configure environment variables

Set the following variables in the same terminal where you will run the app:

```bash
export CLIENT_ID="your-spotify-client-id"
export CLIENT_SECRET="your-spotify-client-secret"
export REDIRECT_URI="http://localhost:5000/callback"
export CONFIG_SCOPE="user-top-read"
export REDIS_URL="redis://localhost:6379/0"
```

Generate a Fernet key for both Flask session signing and encryption of cached Spotify tokens:

```bash
python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())'
```

Copy the generated value and set it as `TOKEN_ENCRYPTION_KEY`:

```bash
export TOKEN_ENCRYPTION_KEY="paste-the-generated-key-here"
```

Keep this key private and stable between app restarts. If it is lost or changed, existing cached tokens cannot be decrypted and users will need to authorize again. These shell exports only last for the current terminal session; set the variables again in a new terminal. Do not commit credentials or the encryption key.

### 5. Start the app

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000). The app redirects you to Spotify to sign in and approve access, then returns you to the comparison page. The requested Spotify permission is `user-top-read`, which allows reading your top artists and tracks.

## How it works

1. Visiting `/` without a Spotify session redirects to `/login`.
2. Spotify authorization returns to `/callback`; the app checks the OAuth state before accepting the response.
3. Spotify tokens are cached in Redis under a per-session key and encrypted using `TOKEN_ENCRYPTION_KEY`.
4. The home page requests top artists, tracks, and artist genres for all three Spotify time ranges and renders them in `templates/index.html`.

The browser session cookie is configured as `Secure`, `HttpOnly`, and `SameSite=Lax`. The built-in Flask development server is intended for local development, not production hosting. Production deployment should use HTTPS and a production WSGI server.

## Project files

- `app.py` — Flask routes and Spotify OAuth flow.
- `secure_token_storage.py` — encrypted Redis token-cache handler.
- `spotipy_requests.py` — Spotify top-item and genre requests, plus formatting helpers.
- `templates/index.html` and `static/` — page template and styles.
- `persist_json.py` — experimental JSON-to-SQLite persistence helpers.

The `/persist` route is experimental: its JSON/database-writing calls are currently commented out, and it does not render the genre lists. The normal home page is the supported way to view the current comparison; data persistence is not currently enabled.
