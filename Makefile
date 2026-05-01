.PHONY: setup backend frontend dev create-admin test

setup:
	@echo "Setting up FaceRoll..."
	cd backend && python -m venv .venv && .venv/bin/pip install -r requirements.txt
	cd frontend && npm install
	cp -n .env.example .env || true
	mkdir -p data/uploads data/thumbnails
	@echo "Done. Copy .env and update values, then run: make create-admin"

backend:
	cd backend && .venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev

dev:
	@echo "Start backend and frontend in separate terminals:"
	@echo "  make backend"
	@echo "  make frontend"

create-admin:
	cd backend && .venv/bin/python -m app.cli create-admin

test:
	cd backend && .venv/bin/pytest tests/ -v
