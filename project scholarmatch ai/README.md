# ScholarMatch AI — Working Website (Flask + SQLite)

Your landing-page design (purple theme, navbar, hero, cards, footer) is kept as-is and extended with real pages.

## Run it (Windows / Mac / Linux)
```bash
cd ScholarMatch-AI-App
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 — the database (`instance/scholarmatch.db`) and sample scholarships are created automatically on first run.

## What works
| Feature (from your PPT / plan) | Where |
|---|---|
| Register + secure login (hashed passwords, sessions, CSRF, login rate-limit) | /register, /login |
| Student profile -> personal dashboard | /profile, /dashboard |
| Scholarship discovery + search/filter | /scholarships |
| Automated eligibility matching, explained in simple words | /scholarship/<id> |
| Quick eligibility check without an account | /scholarships |
| Personalised document checklist + step-by-step guidance | /scholarship/<id>, /apply/<id> |
| Document Vault (private per user, PDF/JPG/PNG up to 5 MB, content-checked) | /vault |
| Apply kit: official link + vault files in checklist order (ZIP) — works without the vault too | /apply/<id> |
| Application tracking + deadline notifications (bell icon) | /applications, /dashboard |
| Multilingual UI: English / தமிழ் / हिन्दी (key screens) | language switch in navbar |
| Chatbot side-by-side with the page | right panel / 💬 button |

## Chatbot with real AI (optional)
Works out of the box with rule-based answers from the database. For LLM answers set an API key before running:
```bash
set ANTHROPIC_API_KEY=your_key      # Mac/Linux: export ANTHROPIC_API_KEY=your_key
```

## Important honest notes
* Scholarship data in `seed_data.py` is **sample data** (rules, amounts, dates simplified). Deadlines are generated relative to the first run. Replace with verified data from official portals before real use.
* Official portals (NSP etc.) have their own upload screens, so files **cannot be auto-pushed** into them from here; the apply kit gives your documents in order to attach there.
* For production: set `SECRET_KEY`, run behind HTTPS with gunicorn/waitress, and move to MySQL/PostgreSQL (the SQL here is standard; only the connection code in `app.py` changes).
* Add a scholarship: edit `seed_data.py` (delete `instance/scholarmatch.db` to reseed) or insert into the `scholarships` table.

## Files
`app.py` backend · `schema.sql` tables · `seed_data.py` sample data · `i18n.py` translations · `templates/` pages · `static/css/style.css` your original design · `static/css/app.css` new pages
