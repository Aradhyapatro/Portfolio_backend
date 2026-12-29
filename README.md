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
- **Environment variables:** `GROQ_API_KEY`, `FRONTEND_URL`

Set `FRONTEND_URL` to the exact deployed frontend origin, without a trailing
slash, for example `https://portfoliofrontendreact.vercel.app`. This value
controls which browser origin Flask-CORS permits. For local development, use
`http://localhost:5173`.

To add `FRONTEND_URL` on Render:

1. Open the Render dashboard and select the backend web service.
2. Open **Environment** in the service sidebar.
3. Select **Add Environment Variable**.
4. Enter `FRONTEND_URL` as the key and the frontend origin as the value.
5. Select **Save Changes**. Render will redeploy the service, or you can
   manually select **Manual Deploy > Deploy latest commit**.

If `GROQ_API_KEY` is not present, the application also checks
`RENDER_GROQ_API_KEY`. Add the Groq key as a Render secret/environment
variable before deploying.