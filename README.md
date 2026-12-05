# Kraken’s Mystic Mission
React + Vite (Vercel), FastAPI (Render), Supabase PostgreSQL. Original TechHub/GIET island names and artwork retained. One event per database schema. No demo acceptance or browser-only scores.

## Gameplay
1. Organizer opens `/admin`, enters ADMIN_KEY, creates one-use invitations for named participants and privately distributes them. Each participant claims one invitation, names their ship, chooses a vessel and C, Java or Python. Invitations cannot be reused. Register all participants before launch.
2. Organizer starts a shared 180-minute clock (configurable). Participants solve two questions per island, ten in total. Islands 1–4 are Round 2; island 5 is Round 3. Registration/ship selection is Round 1. This is a continuous race, not separately timed rounds. Correct answers unlock the next gate automatically.
3. First participant to finish all ten gates (server-recorded acceptance timestamp) wins. Incomplete entrants rank by progress then time of last advancement. Disqualified and defeated participants cannot resume. The board polls every 2.5 seconds.
4. Tab hiding, window blur and page exit are reported as a disqualification during active play. A confirmation is required to declare defeat. Organizer can manually disqualify. Browser monitoring is best-effort: it can be bypassed, false positives are possible, and reporting can fail if the browser/network dies. Use on-site supervision. Do not treat this as secure lockdown software. Refresh counts as page exit.

## Deployment
### 1. Supabase
Create a project. In SQL Editor execute `database/schema.sql`. From Connect obtain the **transaction pooler or session pooler connection string**, replace password, and use SSL (`sslmode=require`). If using transaction pooler, disable prepared statements (the application does this). Keep the database password only in Render, never Vercel. RLS is enabled and anonymous/authenticated Data API access to competition tables is revoked. The backend connects using PostgreSQL credentials.

### 2. Code judge (required additional service)
Provision a trusted isolated Judge0 CE-compatible instance supporting batch submissions, Python, C and Java. Use authentication, enforce sandbox resource limits and disable network access at the judge itself; never execute untrusted code on the API host. Configure JUDGE0_URL and optional JUDGE0_TOKEN/JUDGE0_TOKEN_HEADER. Default language IDs 71/50/62 may vary; verify them using the judge's `/languages` endpoint. Judge must support base64 batch submissions and polling. No public judge URL or credentials are bundled. Do not send contest code to unapproved services. Test capacity and latency before a real event. Each attempt runs 5–7 separate tests, so budget capacity accordingly.

### 3. Render
Push this directory to a private Git repository. Create a Python Web Service with root directory `backend` (or use the root `render.yaml` Blueprint). Build: `pip install -r requirements.txt`. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`. Set `DATABASE_URL`, `ADMIN_KEY` (at least 24 random characters), `FRONTEND_ORIGINS`, `JUDGE0_URL`, and judge token if required. See `backend/.env.example`. Health endpoint `/health` checks the database and reports whether judge URL is configured, not whether it works. Prefer an always-on instance for the event. Copy API HTTPS URL.

### 4. Vercel
Import repository; root directory `frontend`, framework Vite, build `npm run build`, output `dist`. Set `VITE_API_URL` to Render HTTPS URL (no `/api` suffix). Deploy; add exact production Vercel origin to Render `FRONTEND_ORIGINS` (comma-separated; no trailing slash). Redeploy backend if needed. `/admin` is the organizer UI; backend requires the secret for every admin call. Never put admin key in frontend env. Vercel rewrites support direct navigation to `/admin`.

## Local run
Python 3.12, Node 20/22. Set the variables in backend/.env.example in your shell (or copy to `.env` and use `uvicorn --env-file .env main:app --reload`; install requirements first). Use a separate Supabase test database. In frontend copy `.env.example` to `.env.local`, run `npm install`, then `npm run dev`. Open localhost:5173. Admin at `/admin`.

## Verification checklist before event
- Confirm DB migration and `/health`; ensure an actual correct and incorrect submission in each language works with your judge. Test Java class Main. Hidden cases are stored server-side only.
- Join two separate devices using different invitation codes; launch a test event; check shared timer and rank; test wrong answer, repeated submit, duplicate invitation and correct advancement.
- Verify tab switching locks account after reload, declared defeat is permanent, organizer disqualification wins over in-flight submissions, deadline expires active accounts. Check browser and network failure cases. Use a disposable database because event start is one-time; no public reset endpoint.
- Load-test expected concurrency, judge queues and database connections. Synchronous judging requests may fail behind hosting timeouts or under load; stale pending attempts can be retried after 100 seconds. For large competitions use a durable job queue/worker and capacity planning.
- Question variants currently change divisors for three problems, not all ten; many prompts are common. Not a guarantee of unique questions. Expand and calibrate bank if needed. Judge output comparison trims outer whitespace; exact remaining output required. No plagiarism detector is included.
- Finish positions reflect judge acceptance time, including judge queue latency. Monitor judge performance for fairness. No live deployment or external judge/DB integration test is implied by this source package.

## Package verification
Python sources compiled successfully; question configuration and pair-count unit tests passed; React JSX syntax parsed successfully using TypeScript. Full Vite build was not run because npm registry access was unavailable in the packaging environment. FastAPI runtime was not exercised because psycopg dependencies were unavailable. Database and judge service integration, browser behavior and load testing remain required. Run `python -m unittest discover -s tests -v` from backend to repeat included unit checks.
