
# bb

Sports Betting Analysis API with a lightweight Tailwind CSS dashboard.

## Dashboard

The root route (`/`) now serves a Neumorphic styled interface built with
Tailwind CSS. It lets you search for leagues such as "Italian Soccer" and
displays:

* Top Serie A and Serie B matches with predicted outcomes
* Recommended parlay locks
* Recommended single-bet locks

The interface consumes the `/sports-betting/analyze/` endpoint and renders
results in an admin-style layout.

## Development

Install dependencies and run the API:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open `http://localhost:8000` in a browser to use the dashboard.
