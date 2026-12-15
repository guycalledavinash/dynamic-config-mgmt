# Enterprise dynamic configuration management POC

This repository is a local Kubernetes/Ansible proof of concept for the
reference Airbnb replica. The inspected reference uses an Express gateway plus
auth, listing, booking, review, and notification gRPC services; it has MongoDB
and Redpanda/Kafka dependencies, but no payment service. This POC deliberately
does not copy that application. Instead it provides a small payment-service
adapter that demonstrates the runtime configuration patterns those services
can adopt.

## Architecture

- A file-backed Python configuration provider serves a versioned payment
  document from a Kubernetes ConfigMap.
- Stable and canary payment Deployments fetch configuration at request time and
  persist the last valid document to a local cache volume. They neither restart
  nor replace in-flight requests when the ConfigMap changes.
- NGINX Ingress canary annotations route a configurable percentage of requests
  to the canary. Replica counts are not traffic weights; this POC requires the
  NGINX Ingress controller for approximate weighted routing.
- Ansible validates, renders, and applies desired state. Rollback restores the
  versioned last-known-good ConfigMap and records a non-sensitive audit reason.

## Local prerequisites

Install Python 3.12, Docker, kind or Minikube, kubectl, and Ansible. For local
validation:

```bash
python -m pip install -r requirements-dev.txt
python scripts/validate_config.py config/payment-service.yml
python -m unittest discover -s tests -v
```

Build and load the local image into kind (replace `kind` with your cluster
name if needed), then install an NGINX Ingress controller before canary tests:

```bash
docker build -t dynamic-config-poc:local -f services/Dockerfile .
kind load docker-image dynamic-config-poc:local
ansible-playbook playbooks/deploy.yml
```

## Seven POC use cases

1. **Runtime payment timeout:** run `ansible-playbook playbooks/update-config.yml -e config_file=config/payment-service-v2.yml`; query `/config` or `/pay` to observe version `v2` and `timeout_seconds: 10` without a pod restart.
2. **Invalid configuration:** `ansible-playbook playbooks/validate-config.yml -e config_file=config/invalid-payment-service.yml` fails before any ConfigMap is applied.
3. **Canary rollout:** `ansible-playbook playbooks/canary-rollout.yml` advances 10, 25, 50, 75, and 100 percent only after canary readiness and `/healthz` checks. Set `-e canary_pause=true` or `-e canary_cancel=true` to stop it.
4. **Automatic rollback:** publish `config/payment-service-bad.yml` to simulate errors; canary health fails, traffic is set to zero, and `playbooks/rollback.yml` restores `last-known-good.yml`. Re-running rollback is safe.
5. **Provider outage:** `python scripts/simulate_provider_outage.py` demonstrates last-known-good cache use. With no cache at startup, the payment health endpoint returns unavailable instead of accepting empty configuration.
6. **Drift:** change `payment-stable` replicas with kubectl, then run `ansible-playbook playbooks/detect-drift.yml`. It reports only; `playbooks/remediate-drift.yml` is the explicit repair action.
7. **Credential rotation:** set mock values only in the local environment, then run `ansible-playbook playbooks/rotate-db-credentials.yml`. It validates and stages `database-credentials-next` without command-line secrets or value logging. A real deployment must add application dual-credential support and an actual database connection check before retiring old credentials.

## Security and limitations

Never commit real credentials. `kubernetes/secrets/database-credentials.example.yml`
contains placeholders only. For the local credential demonstration use, for
example, `DB_USERNAME=localuser` and a 12+ character mock password in the
environment. No cloud account, AWS service, real database, or production
Airbnb workload is required or contacted by this POC.

The Kubernetes and Ansible workflows are validated statically in CI. Running
the full rollout requires a local kind/Minikube cluster, a loaded local image,
and NGINX Ingress; it is intentionally not claimed as a live-cloud test.
