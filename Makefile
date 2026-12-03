.PHONY: install css dev serve docker-up docker-down clean

PORT ?= 8090

install:            ## Python venv + npm deps
	python3 -m venv .venv
	./.venv/bin/pip install --upgrade pip
	./.venv/bin/pip install -r requirements.txt
	npm install

css:                ## Rebuild assets/css/tailwind.css from index.html
	npm run build:css

dev:                ## Tailwind watch + uvicorn --reload (http://localhost:$(PORT))
	npm run dev -- --host 0.0.0.0 --port $(PORT)

serve:              ## Run the server only (http://localhost:$(PORT))
	./.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port $(PORT)

docker-up:          ## Build + start the container
	docker compose up -d --build

docker-down:        ## Stop the container
	docker compose down

clean:
	rm -rf .venv node_modules __pycache__ app/__pycache__
