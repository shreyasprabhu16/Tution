# Deployment Guide (Vercel Serverless or Vercel + Render + Managed PostgreSQL)

## Why `502 Bad Gateway (DNS_HOSTNAME_NOT_FOUND)` Happens
On `https://jnanasiritution.vercel.app`, requests to `/api/*` return `HTTP 502` with `X-Vercel-Error: DNS_HOSTNAME_NOT_FOUND` when:
- Vercel is running an older commit whose `vercel.json` rewrites `/api/(.*)` to a placeholder or non-existent backend hostname (such as `YOUR_BACKEND_DOMAIN` or an undeployed Render URL).
- Or Vercel's **Root Directory** is set to `frontend`, which ignores the root [vercel.json](../vercel.json) and skips deploying [api/index.py](../api/index.py).

## Option 1 (Recommended): Single-Project Vercel Deployment (Frontend + FastAPI Serverless)
The repository root already includes [vercel.json](../vercel.json), [requirements.txt](../requirements.txt), and [api/index.py](../api/index.py) (which wraps `backend/app/main.py`).

1. Push this repository to GitHub (keep `.env`, `*.db`, and service-account JSON gitignored).
2. In **Vercel → Project Settings → General**:
   - **Root Directory**: leave blank / repository root (`.`) — do **NOT** set it to `frontend`.
   - Build & Output settings come automatically from root `vercel.json` (`frontend/dist`).
3. In **Vercel → Project Settings → Environment Variables**, add:
   - `DATABASE_URL` = your managed PostgreSQL URL (Neon, Supabase, Vercel Postgres, or Render Postgres).
     - `backend/app/database.py` automatically normalizes `postgres://` and `postgresql://` to `postgresql+psycopg://`, strips unsupported `pgbouncer` query params, and disables server-side prepared statements on Vercel for pooler compatibility.
   - `JWT_SECRET_KEY` = strong random 48+ char secret (`python -c "import secrets; print(secrets.token_urlsafe(48))"`).
   - `ENVIRONMENT` = `production`
   - `COOKIE_SECURE` = `true`
   - `COOKIE_SAMESITE` = `lax`
   - `CORS_ORIGINS` = `https://jnanasiritution.vercel.app`
   - Optional: `ADMIN_SETUP_TOKEN` (remove after completing `/setup`).
4. Leave `VITE_API_BASE_URL` unset (or `/api`) so requests stay same-origin and `HttpOnly` auth cookies work cleanly.
5. Redeploy Vercel and confirm `https://jnanasiritution.vercel.app/api/health` returns:
   ```json
   {"status":"ok","service":"JNANASIRI API","database":"ok","jwt_configured":true,"runtime":"vercel-serverless"}
   ```
6. To migrate existing local SQLite student records (e.g., `backend/jnanasiri_local.db`) to PostgreSQL without losing data:
   ```bash
   python backend/scripts/migrate_sqlite_to_postgres.py
   ```

## Option 2: Separate Backend (Render/Railway + Managed PostgreSQL)
1. Deploy the backend via Render Blueprint ([render.yaml](../render.yaml)) or Railway.
2. Add `ADMIN_SETUP_TOKEN` in Render Environment Variables and confirm `https://<your-backend-url>/api/health` returns `{"status":"ok"}`.
3. In **Vercel → Project Settings → Environment Variables**, set:
   - `VITE_API_BASE_URL=https://<your-backend-url>/api`
   (With cross-origin `VITE_API_BASE_URL`, set `COOKIE_SAMESITE=none` and `COOKIE_SECURE=true` on the backend, OR use a same-origin rewrite in `frontend/vercel.json` pointing to your real live backend URL.)
4. Never leave a placeholder hostname in `vercel.json`, and never add Google Drive URLs, folder IDs, or secrets as `VITE_*` variables.
