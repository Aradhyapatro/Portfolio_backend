# Groq API check

Run `checkgroq` to verify that the Groq API key is configured and accepted.
The command checks `GROQ_API_KEY` first, then `RENDER_GROQ_API_KEY` as a
Render-specific fallback:

```sh
checkgroq
```

## Render deployment

Use these settings for a Render web service:

- **Runtime:** Python
- **Build command:** `pip install -r requirements.txt`
- **Start command:** `gunicorn app:app --bind 0.0.0.0:$PORT`
- **Environment variable:** `GROQ_API_KEY`

If `GROQ_API_KEY` is not present, the application also checks
`RENDER_GROQ_API_KEY`. Add the Groq key as a Render secret/environment
variable before deploying.