.PHONY: help validate test probe-source preview-website preview-trial \
	ovh-configure ovh-preflight ovh-secrets ovh-deploy ovh-deploy-website ovh-bootstrap ovh-reset ovh-verify

OVERLAY ?= k8s/overlays/ovh-mks
PORT ?= 8088

help:
	@echo "AV Rental (Signals) — common commands"
	@echo ""
	@echo "Local validation & preview:"
	@echo "  make validate         Render Kustomize, check scripts, JSON, and Compose"
	@echo "  make test             Run unit tests (manifests & SCENARIO verifier)"
	@echo "  make probe-source     Check whether official Signals source is available"
	@echo "  make preview-website  Serve standalone distribution website on 127.0.0.1:$(PORT)"
	@echo "  make preview-trial    Serve /trial/ sandbox portal on 127.0.0.1:$(PORT)"
	@echo ""
	@echo "OVH MKS deployment & operations:"
	@echo "  make ovh-configure    Configure domain/registry/email (pass ARGS='...')"
	@echo "  make ovh-preflight    Run OVH deployment preflight checks (OFFLINE=1 to skip cluster)"
	@echo "  make ovh-secrets      Create/update in-cluster secrets idempotently"
	@echo "  make ovh-deploy         Apply $(OVERLAY) and wait for rollouts"
	@echo "  make ovh-deploy-website Deploy standalone website (k8s/website) to OVH MKS"
	@echo "  make ovh-bootstrap    Run one-shot DB bootstrap Job"
	@echo "  make ovh-reset        Trigger manual sandbox reset Job"
	@echo "  make ovh-verify       Inspect cluster health and optional BASE_URL endpoints"

validate:
	kubectl kustomize k8s/base >/dev/null
	kubectl kustomize k8s/overlays/ovh-mks >/dev/null
	kubectl kustomize k8s/overlays/ovh-managed-db >/dev/null
	kubectl kustomize k8s/website >/dev/null
	for s in docker/entrypoint.sh docker/prod-entrypoint.sh scripts/*.sh scripts/trial/*.sh; do sh -n "$$s"; done
	for s in scripts/ovh/*.sh scripts/preview-website.sh; do bash -n "$$s"; done
	python3 -m py_compile scripts/trial/verify-scenario.py
	python3 -m json.tool docker/landing/config.example.json >/dev/null
	python3 -m json.tool website/site-config.example.json >/dev/null
	python3 -m json.tool website/site-config.json >/dev/null
	POSTGRES_PASSWORD=local-check docker compose --profile application config --quiet
	@echo "PASS: all validation checks succeeded."

test:
	python3 -m unittest discover -s tests -v

probe-source:
	./scripts/probe-source.sh

preview-website:
	./scripts/preview-website.sh website $(PORT)

preview-trial:
	./scripts/preview-website.sh trial $(PORT)

ovh-configure:
	./scripts/ovh/configure.sh $(ARGS)

ovh-preflight:
	./scripts/ovh/preflight.sh $(if $(filter 1 true,$(OFFLINE)),--offline,)

ovh-secrets:
	./scripts/ovh/create-secrets.sh

ovh-deploy:
	./scripts/ovh/deploy.sh $(OVERLAY)

ovh-deploy-website:
	kubectl apply -k k8s/website
	kubectl -n av-rental-website rollout status deployment/av-rental-website --timeout=180s

ovh-bootstrap:
	./scripts/ovh/bootstrap.sh

ovh-reset:
	./scripts/ovh/reset-now.sh

ovh-verify:
	BASE_URL="$(BASE_URL)" ./scripts/ovh/verify-trial.sh
