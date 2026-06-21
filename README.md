# Porto (frontend + backend)

Small full-stack project with separate frontend and backend directories and Dockerfiles for each.

> [!IMPORTANT]
> If you found this on my github, keep in mind this is just remote repository. The real project is on my [Gitlab](git@gitlab.com:mirwanasikin-productions/flask-registry-app.git). Consider to go to my Gitlab Instead.

## Repository structure

- backend/
  - app.py — Python backend entrypoint
  - requirements.txt — Python dependencies
  - Dockerfile — Docker image for backend
- frontend/
  - index.html — Static frontend
  - nginx.conf — Nginx configuration to serve frontend
  - Dockerfile — Docker image for frontend
- LICENSE
- README.md

## Goals

This repository contains a minimal backend (Python) and a static frontend served with Nginx. Each part can be run independently for development or packaged with Docker for deployment.

## Prerequisites (development)

- Linux
- Python 3.8+ and pip
- Node (only if you intend to use a frontend toolchain — not required for plain static HTML)
- Docker (optional, for containerized runs)
- (Optional) virtualenv or venv for Python isolation

Project root (commands below assume you are in):
/home/irwan/Portfolio/porto/app

## Backend — Local development

1. Create and activate a virtual environment:
   python3 -m venv .venv
   source .venv/bin/activate

2. Install dependencies:
   pip install -r backend/requirements.txt

3. Run the backend:
   - If backend/app.py exposes a Flask app or a script that runs a server, run:
     python backend/app.py
   - If the project uses Flask CLI, you can also try:
     export FLASK_APP=backend/app.py
     export FLASK_ENV=development
     flask run --host=0.0.0.0 --port=8000

4. Backend default address (example):
   <http://localhost:8000>

Note: If app.py requires environment variables, create a .env or export them before running. Check backend/app.py for required variables.

## Frontend — Local development

The frontend is static HTML served by Nginx in production. To view quickly during development:

- Open frontend/index.html in the browser:
  xdg-open frontend/index.html

To build and serve via Nginx (containerized) see Docker section.

## Docker — Build and run

Build images from project root:

- Backend:
  docker build -t porto-backend ./backend

- Frontend:
  docker build -t porto-frontend ./frontend

Run containers (example ports):

- Backend (expose port 8000):
  docker run --rm -p 8000:8000 --name porto-backend porto-backend

- Frontend (Nginx, expose port 80):
  docker run --rm -p 80:80 --name porto-frontend porto-frontend

If the frontend is expected to proxy API requests to the backend, update frontend/nginx.conf to point to the backend container host/port and run both containers on the same Docker network:
docker network create porto-net
docker run -d --network porto-net --name porto-backend porto-backend
docker run -d --network porto-net -p 80:80 --name porto-frontend porto-frontend

## Example docker-compose snippet

You can create a docker-compose.yml with the following as a starting point:

version: "3.8"
services:
backend:
build: ./backend
container_name: porto-backend
ports: - "8000:8000"
environment: # - EXAMPLE_ENV=value
frontend:
build: ./frontend
container_name: porto-frontend
ports: - "80:80"
depends_on: - backend

Save as docker-compose.yml and run:
docker-compose up --build

## Testing

No test runner is included by default. If backend includes tests, run them with your chosen framework (pytest/unittest):
cd backend
pytest

## Linting & Formatting

No linters are configured by default. For Python projects consider:
pip install flake8 black
black backend/
flake8 backend/

## Deployment

- Build images and push to a container registry, then deploy using your preferred orchestrator (Docker, Kubernetes, etc.).
- Alternatively, serve the static frontend via any static hosting and host the backend on a VM or platform-as-a-service.

## Contributing

- Create issues for bugs or feature requests.
- Fork, create a branch, run tests and open a PR.

## License

See LICENSE file in repository root.

## Notes / Next steps

- Inspect backend/app.py to confirm the framework and any required environment variables.
- Add a docker-compose.yml if orchestration is required.
- Add .env.example listing required env vars for easier developer onboarding.

```

```
