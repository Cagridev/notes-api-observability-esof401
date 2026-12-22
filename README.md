# Notes API – Deploy & Observe

![CI](https://github.com/Cagridev/notes-api-observability-esof401/actions/workflows/ci.yml/badge.svg)

A small FastAPI notes service that is packaged with Docker, built and tested by a GitHub Actions pipeline, and observed with Prometheus, Grafana and Loki.

ESOF401 Software Deployment and Maintenance – Final Assignment
**Çağrı Kalabalık – 20222022414**

## Tools

| Phase | Tool | What it does here |
|---|---|---|
| Packaging | Docker + Docker Compose | Builds the app image and starts the whole stack with one command |
| Deployment (CI/CD) | GitHub Actions | build → test → package, then pushes the image to GHCR |
| Monitoring | Prometheus + Grafana | Scrapes `/metrics` and shows request rate and response time |
| Logging (bonus) | Grafana Loki + Alloy | Collects the app's JSON logs and makes them searchable in Grafana |

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Returns `{"status": "ok"}` |
| POST | `/notes` | Creates a note (`title` required, 1–100 chars) |
| GET | `/notes` | Lists all notes |
| GET | `/notes/{id}` | Returns one note, or 404 if it does not exist |
| GET | `/slow` | Waits 1–2 seconds on purpose (for the response-time demo) |
| GET | `/metrics` | Prometheus metrics |

Interactive API docs: http://localhost:8000/docs

## Run everything

Requirements: Docker Desktop (or Docker Engine with Compose v2), about 8 GB RAM.

```bash
git clone https://github.com/Cagridev/notes-api-observability-esof401.git
cd notes-api-observability-esof401
docker compose up -d --build
```

Wait about 30 seconds, then open:

| Service | URL | Notes |
|---|---|---|
| Notes API | http://localhost:8000/docs | |
| Prometheus | http://localhost:9090/targets | `notes-api` should be **UP** |
| Grafana | http://localhost:3000 | user `admin`, password `admin` (see below) |

The Grafana data sources (Prometheus, Loki) and the dashboard
**"Notes API - Cagri Kalabalik 20222022414"** are loaded automatically from `monitoring/grafana/provisioning`.

To use a different Grafana password, set it before starting:

```bash
# Linux / macOS
export GRAFANA_ADMIN_PASSWORD=your-password
# Windows PowerShell
$env:GRAFANA_ADMIN_PASSWORD="your-password"
```

Stop everything:

```bash
docker compose down
```

## Generate traffic

The script sends about 300 random requests (normal requests, 404s, 422s and slow requests) and prints a summary of status codes.

```bash
pip install httpx
python scripts/generate_traffic.py
```

Then check:

- **Grafana → Dashboards → Notes API**: request rate and p95 response time
- **Grafana → Explore → Loki**:
  - all app logs: `{container="notes-api"}`
  - only errors: `{container="notes-api"} | json | level="ERROR"`
  - search: `{container="notes-api"} |= "20222022414"`

## Run locally without Docker (development)

```bash
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1   Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
python -m pytest -v
```

## CI/CD pipeline

`.github/workflows/ci.yml` runs on every push and pull request to `main`:

1. **build** – installs dependencies and checks that the code compiles
2. **test** – runs the pytest suite
3. **package** – builds the Docker image and, on push, publishes it to
   `ghcr.io/cagridev/notes-api-observability-esof401` (tags: `latest` and the commit SHA)

No secrets are stored in the repository; the pipeline uses the built-in `GITHUB_TOKEN`.

## Project structure

```
app/main.py                      FastAPI app (endpoints, JSON logging, metrics)
tests/test_main.py               pytest tests
scripts/generate_traffic.py      traffic generator
Dockerfile, .dockerignore        app image
docker-compose.yml               app + Prometheus + Grafana + Loki + Alloy
.github/workflows/ci.yml         CI/CD pipeline
monitoring/prometheus/           prometheus.yml (scrape config)
monitoring/grafana/provisioning/ data sources and dashboard
monitoring/loki/                 loki-config.yaml
monitoring/alloy/                config.alloy (log collector)
```