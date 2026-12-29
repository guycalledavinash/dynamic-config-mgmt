# Dynamic configuration foundation

This lightweight POC uses Ansible as the source-of-truth workflow for validating
payment-service configuration and generating a Kubernetes ConfigMap. It does
not require a Kubernetes cluster, Docker, cloud credentials, or the external
Airbnb application.

## Structure

```text
config/payment-service.yml       source configuration
playbooks/validate-config.yml    validation playbook
playbooks/render-config.yml      local ConfigMap generation
templates/payment-configmap.yml.j2
tests/invalid-payment-service.yml intentionally rejected fixture
.github/workflows/config-validation.yml CI validation
```

## Install Ansible

```bash
python -m pip install ansible-core==2.17.7
```

## Validate and render

Run the normal validation:

```bash
ansible-playbook playbooks/validate-config.yml
```

Override the source file when needed:

```bash
ansible-playbook playbooks/validate-config.yml \
  -e config_file=config/payment-service.yml
```

Generate `build/payment-service-config.yml` locally; no Kubernetes cluster is
contacted:

```bash
ansible-playbook playbooks/render-config.yml
```

The generated manifest is a `ConfigMap` named `payment-service-config` whose
`payment-service.yml` data entry contains the validated YAML configuration.

## Test rejection of invalid input

The fixture uses `timeout_seconds: -5` and must fail validation:

```bash
ansible-playbook playbooks/validate-config.yml \
  -e config_file=tests/invalid-payment-service.yml
```

GitHub Actions runs the syntax check, valid validation, ConfigMap generation,
generated-YAML check, and invalid-configuration rejection with pinned Ansible.
