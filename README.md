# Portfolio Backend

Flask backend for portfolio chatbot validation and chat requests.

## Requirements

- Python 3.14 or later, but below Python 4.0
- Groq API access
- A deployed or locally running frontend

## Local setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Add the required environment variables to a `.env` file:

   ```dotenv
   GROQ_API_KEY=your_groq_api_key
   FRONTEND_URL=http://localhost:5173
   ```

4. Start the development server:

   ```bash
   python app.py
   ```

## Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `GROQ_API_KEY` | Yes | Groq API key used by the chatbot. |
| `RENDER_GROQ_API_KEY` | No | Render-specific fallback for `GROQ_API_KEY`. |
| `FRONTEND_URL` | Yes | Exact frontend origin permitted by Flask-CORS. |

`FRONTEND_URL` must not include a trailing slash. For example:

- Local development: `http://localhost:5173`
- Production: `https://portfoliofrontendreact.vercel.app`

## Groq API check

Run the following command to verify that the configured Groq API key is
accepted:

```bash
checkgroq
```

The command checks `GROQ_API_KEY` first, then falls back to
`RENDER_GROQ_API_KEY`.

## Render deployment

Use these settings for a Render web service:

| Setting | Value |
| --- | --- |
| Runtime | Python |
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn app:app --bind 0.0.0.0:$PORT` |

### Add environment variables

1. Open the **Render Dashboard**.
2. Select your backend web service.
3. Open **Environment** in the service sidebar.
4. Select **Add Environment Variable**.
5. Add:

   | Key | Value |
   | --- | --- |
   | `GROQ_API_KEY` | Your Groq API key |
   | `FRONTEND_URL` | Your exact frontend origin |

6. Select **Save Changes**. Render will redeploy automatically.

If needed, manually redeploy with **Manual Deploy → Deploy latest commit**.

> [!NOTE]
> Store `GROQ_API_KEY` as a Render secret/environment variable. Never commit
> API keys or `.env` files to the repository.
