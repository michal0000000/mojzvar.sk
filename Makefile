.PHONY: install build dev serve preview docker-up docker-down clean

HOST ?= 0.0.0.0
PORT ?= 8090

install:            ## Python venv + npm deps
	python3 -m venv .venv
	./.venv/bin/pip install --upgrade pip
	./.venv/bin/pip install -r requirements.txt
	npm install

build:              ## Vite production build -> dist/
	npm run build

dev:                ## Vite dev server (http://localhost:$(PORT))
	npm run dev -- --host $(HOST) --port $(PORT)

serve:              ## FastAPI serving dist/ (needs `make build` first)
	npm run serve

preview:            ## Vite preview of dist/ (http://localhost:$(PORT))
	npm run preview -- --host $(HOST) --port $(PORT)

docker-up:          ## Build + start the container
	docker compose up -d --build

docker-down:        ## Stop the container
	docker compose down

clean:
	rm -rf .venv node_modules dist __pycache__ app/__pycache__
