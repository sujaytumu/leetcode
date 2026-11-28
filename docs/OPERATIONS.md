# Keeping the app healthy (Render + Neon + Vercel)

API: https://leetcode-api-i731.onrender.com  (health: /actuator/health -> {"status":"UP"})

## One-time setup
1. **Uptime monitor (free):** uptimerobot.com -> New monitor -> HTTP(s) -> URL = the health URL above -> every 5 minutes -> add your email. It keeps the server awake and emails you when it is down.
2. **Revoke old GitHub tokens:** GitHub -> Settings -> Developer settings -> Personal access tokens. Create a new one only when needed, for this repo only (Contents: read & write).
3. **Render -> service -> Environment:** these must exist: SPRING_PROFILES_ACTIVE=prod, DB_URL (jdbc:postgresql://...?sslmode=require), DB_USER, DB_PASSWORD, CORS_ALLOWED_ORIGINS (Vercel URL, no trailing /), FRONTEND_URL, AUTH_SECRET (never change), EXEC_LOCAL=true.
4. **Render -> Settings:** Health Check Path = /actuator/health.
5. **Vercel -> Settings -> Environment Variables:** NEXT_PUBLIC_API_URL = the Render URL (no trailing /). Redeploy after changing it.

## Weekly (2 minutes)
- Open the health URL in a browser: it should answer {"status":"UP"} within a second.
- Render -> Events: look for crashes or failed deploys. Render -> Logs: find "Started ... in N seconds".
- Neon -> Monitoring: compute hours used (free plan has a monthly limit).
- Vercel -> Deployments: the latest should be green.

## If something is wrong
- Slow first load: the server was asleep; the monitor in step 1 prevents it.
- Everyone logged out: AUTH_SECRET changed. Restore the old value.
- Browser says blocked / CORS: CORS_ALLOWED_ORIGINS does not match the Vercel URL.
- Run/Submit fails: check EXEC_LOCAL=true, then Render logs.
- Free plan hours: one always-awake Render service uses ~744 of the 750 free hours per month; a second one will run out.
