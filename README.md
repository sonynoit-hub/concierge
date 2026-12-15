# First Shot Japan

Open site/index.html from the release ZIP. For a fresh checkout, run `python3 build.py` in the project root using Python 3.12 or newer. Run `python3 -m http.server 8000 --directory site --bind 127.0.0.1` for an optional local preview at http://127.0.0.1:8000/.

## Editing

- config.json contains operator, URLs, preview email, price and hour settings. Keep the week and month hours equal unless you also update the comparison explanations.
- locales/ contains one JSON dictionary per language. These are trusted templates. Preserve the inline markup and brace placeholders. Update all languages together, including price descriptions, FAQ answers and policy text.
- assets/ contains the stylesheet, form behavior, logo, social image and illustration. skyline.py can regenerate the illustration. The social PNG is a static asset.
- build.py and plans.py generate site/. Rebuild after edits. Only site/ belongs on the public static host. Keep application source, SMTP credentials and project archives private.

## Launch checklist

1. Confirm domain, DNS, working inbox, available service languages and all pricing. Check the translations. Draft privacy and terms pages are visible but excluded from indexing and sitemap until reviewed. Confirm service scope, retention, provider handling, travel fees, rescheduling and cancellation procedures before setting legal_approved to true.
2. Preview mode intentionally uses an unaddressed draft and local clipboard. The displayed address is a placeholder. Live delivery needs an HTTPS host routing POST /api/inquiry to the WSGI callable inquiry:application. Preserve PATH_INFO and the real client IP through the trusted hosting layer. Use a production server, e.g. Gunicorn behind a reverse proxy. Provide SMTP_HOST, SMTP_PORT (implicit TLS, default 465), SMTP_USER, SMTP_PASSWORD and SMTP_FROM in server environment only. Set the recipient in config.json. The configured base URL must match the browser origin.
3. Set delivery to true only when ready. Rebuild and restart the WSGI process with the same config. The endpoint validates JSON and limits submissions per IP in each process. Apply shared limits at the proxy for multiple workers. Delivery success means SMTP acceptance. There is no database, background retry queue or automatic client reply. Verify receipt and reply routing in the real inbox before promotion. A static host alone cannot deliver forms.
4. Check the generated sitemap.xml and robots.txt on the production domain. The privacy and terms drafts are publicly accessible if uploaded, even with noindex.

## Checks

Run `python3 -m unittest discover -s tests` to exercise the endpoint with simulated SMTP. After building, run `node tests/browser.cjs` with Playwright available to Node and Google Chrome installed. The test uses local files. Set SNAP=yes with a tmp/ directory to save review captures.
