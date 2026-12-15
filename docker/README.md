# Container Setup

Build docker containers using build script
```
./setup.sh -b -s
```

# Plan: Split Landing Page and Runner Stack Into Separate Repos

Status: orbit side implemented (landing page lives in the separate `orbit-landing` repo); runners repo not created yet.

Implemented in this repo:
- Frontend production build uses `baseHref: /orbit/` (`frontend/angular.json`) and is served under `/orbit/` by `nginx.conf` (plain HTTP on port 80, no published host ports, no SSL, no `/api` proxy).
- Landing component removed; `''` redirects to `projects`; the navbar brand links to the portal root `/`.
- All services in `docker-compose.yml` join the external `orbit-net` network; `setup.sh --start` creates it if missing.

Start order: `orbit-net` is created by `setup.sh --start` (or `docker network create orbit-net`), then start the `orbit-landing` stack, which owns host ports 80/443. Orbit is then available at `https://<host>/orbit/`.

Goal: move the landing page and the runner UI/API into their own repos with their own Docker stacks, while keeping host ports 80/443 and linking everything together from the landing page.

Only one container can bind host ports 80/443, so the landing page container becomes the front door. It serves `/` and reverse-proxies the other stacks.

## Target architecture

```
Browser --80/443--> portal (nginx: landing + gateway)
                      /                  -> static landing page (own repo)
                      /orbit/            -> orbit-frontend:80    (this repo)
                      /runners/          -> runners-frontend:80  (runner repo)
                      /api/v1/runners/   -> runners-backend:<port>
                      /api/v1/           -> backend-app:5000
                      File server stays on 8888/8443 as today
```

All stacks join one external Docker network (for example `orbit-net`). The gateway reaches containers by name.

```
docker network create orbit-net
```

## Why path-based routing (not host-based)
- The landing page builds the file server link from `window.location.hostname:8443`, so access is likely by IP or a single hostname.
- Host-based routing needs DNS and a certificate per subdomain.
- Path-based routing keeps one origin and one certificate, so there are no CORS or cookie issues.

## Repo changes

### 1. New portal repo (landing page + gateway in one container)
- Landing page can be plain static HTML/CSS (no Angular needed). Cards become plain links: `/orbit/`, `/runners/status`, `/runners/usage`, file server.
- nginx takes over the SSL block and `/api` proxy from `nginx.conf`.
- Use Docker DNS (`resolver 127.0.0.11`) with variable upstreams so the portal still starts if a stack is down (that app returns 502 instead of nginx failing to boot).
- Order `location` blocks so `/api/v1/runners/` is matched before `/api/v1/`. Runner API URLs keep their current paths and the frontend code does not change.
- Set `absolute_redirect off` so redirects such as `/orbit` -> `/orbit/` do not leak internal host/port.
- Publishes 80/443 and joins `orbit-net`.

### 2. This repo (orbit)
- `dockerfile_frontend`: remove the 80/443 port mappings and SSL generation; serve static files on internal port 80 only.
- Build Angular with `--base-href /orbit/`; serve files under `/orbit/` and use `try_files $uri /orbit/index.html` so deep links work.
- Remove the landing component and change the `''` route to redirect to `projects`. Add a link back to `/`.
- Remove the `/api` proxy from the frontend nginx (the portal handles it).
- Put `frontend-app`, `backend-app` and `mongodb-app` on `orbit-net` (`networks: orbit-net: external: true`). Stop publishing 5000 if nothing outside Docker uses it.
- Remove the runner cards from the landing page only after the runner app is reachable from the new repo (step 4 below).

### 3. New runners repo
- Own backend (the removed runner model, module and routes) and own Angular app built with `--base-href /runners/`.
- Containers publish no ports; they sit on `orbit-net` and the portal reaches them.
- Shared UI pieces that need copying (or a small shared package if more apps appear): `status-badge`, `auto-refresh.service`, styles, Font Awesome setup.
- Decide between reusing `mongodb-app` over `orbit-net` or a dedicated database (dedicated is better isolation).

## Migration order
1. Create `orbit-net` and the portal repo with a gateway that only forwards to the current stack (no visible change).
2. Switch orbit's frontend to the `/orbit/` base path and remove its published ports; verify through the portal.
3. Stand up the runners repo behind `/runners/` and `/api/v1/runners/`.
4. Replace the landing cards with the new links (remove the runner cards from orbit's landing page here).
5. Delete the old landing component from orbit.

## Risks to check
- Hard-coded absolute URLs in Angular code outside `/api/v1` or the base-href.
- `Host` and `X-Forwarded-*` headers must still be forwarded by the portal as in the current nginx config.
- Browsers will still warn about the single self-signed certificate, as today.