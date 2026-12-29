# Groq API check

Run `checkgroq` to verify that the Groq API key is configured and accepted.
The command checks `GROQ_API_KEY` first, then `RENDER_GROQ_API_KEY` as a
Render-specific fallback:

```sh
checkgroq
```