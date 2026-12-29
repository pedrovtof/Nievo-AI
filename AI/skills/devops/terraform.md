---
name: terraform
description: "Interactive local-only Terraform and Terragrunt scaffolding under terraform/ (zero cloud): one dedicated file per concern in terraform/modules/ (versions, providers, variables, locals, data_sources, secrets, main, outputs), modular local sub-modules such as terraform/modules/kubernetes/ (namespace, configmap, secret, service_account, deployment, job, service, ingress), root terraform/terragrunt.hcl with local state backend, and per-environment terraform/environment/[[ENV]]/terragrunt.hcl (dev, stg, prd), with sensitive placeholder-only secrets, collision checks, and zero .env reads."
---

# Local-Only Terraform & Terragrunt Scaffolding (`terraform`)

## Hard Rules

1. **Local-Only, Zero-Cloud Architecture**: Targets **strictly local clusters** (`kind`, `minikube`, `k3d`, `docker-desktop`, `rancher-desktop`, `microk8s`) with **zero cloud dependencies**.
   - MUST use `backend = "local"` in `terraform/terragrunt.hcl` (generating `backend.tf` into a gitignored `.state/` directory).
   - MUST configure `provider "kubernetes"` exclusively with local `kubeconfig` (`config_path`, `config_context`).
   - MUST NOT emit any cloud provider (`aws`, `google`, `azurerm`), cloud remote backend (`s3`, `gcs`, `azurerm`, Terraform Cloud), or cloud-specific resources/annotations (cloud LBs, IAM, cloud secret managers).
2. **One Concern / Resource Per File Under `terraform/`**: Isolate every concern and Kubernetes resource into its own HCL file:
   - **Root module (`terraform/modules/`)**: `versions.tf`, `providers.tf`, `variables.tf`, `locals.tf`, `data_sources.tf`, `secrets.tf`, `main.tf`, `outputs.tf`.
   - **Local K8s child module (`terraform/modules/kubernetes/`)**: `versions.tf`, `variables.tf`, `outputs.tf`, `namespace.tf`, `configmap.tf`, `secret.tf`, `service_account.tf`, `deployment.tf`, `job.tf`, `service.tf`, `ingress.tf`.
   - **Terragrunt**: `terraform/terragrunt.hcl` and per-environment `terraform/environment/[[ENV]]/terragrunt.hcl` (`dev`, `stg`, `prd` local simulations, plus any custom `[[ENV]]`).
3. **Interactive Discovery & Collision Protection**: Read-only inspect `terraform/` (`*.tf`, `*.tfvars`, `*.hcl`), non-secret hints (`kubernetes/`, `docker/`, `DockerFile`/`Dockerfile`, `*env*example*`), and `.gitignore` coverage first. Confirm parameters, selected files/environments, and collision strategy (`preserve`, `merge/update`, `replace`); never silently overwrite existing non-empty files.
4. **Zero `.env` Reads & Sensitive Placeholders**: Never read, print, or edit `.env`, `.env.*`, or `mcp_secrets.env`. Emit only `[[REPLACE_WITH_LOCAL_SECRET]]` defaults (or `get_env("TF_VAR_...", "[[REPLACE_WITH_LOCAL_SECRET]]")` in Terragrunt) and mark every secret variable/output `sensitive = true`. Remind user to keep `*.tfstate`, `*.tfstate.*`, `.terraform/`, `.terragrunt-cache/`, `terraform/.state/`, and `*.tfvars` in `.gitignore` (do not edit `.gitignore` unless confirmed).
5. **No Infrastructure Mutations or Git Commits**: Never run `terraform apply`/`destroy`, `terragrunt apply`/`destroy`, or Git commits/PRs (`git-admin`).

---

## Execution Protocol

1. **Pre-Flight & Interactive Gate** (Hard Rules 1–3): Present existing `terraform/` files plus missing `.gitignore` exclusions (do not edit `.gitignore` unasked), and confirm missing parameters:
   - `[[APP_NAME]]` (RFC 1123 lowercase), `[[KUBECONFIG_PATH]]` (`~/.kube/config`), `[[KUBECONFIG_CONTEXT]]`, namespace pattern (`[[APP_NAME]]-[[ENV]]`), `[[IMAGE]]` & `[[IMAGE_PULL_POLICY]]` (`IfNotPresent` or `Never`), `[[CONTAINER_PORT]]` (`8080`), `[[SERVICE_PORT]]` (`80`), `[[SERVICE_TYPE]]` (`ClusterIP` or `NodePort`), per-env `[[REPLICAS]]` (`dev=1`, `stg=1`, `prd=2`), `[[HEALTH_PATH]]` (`/healthz`), `[[READY_PATH]]` (`/readyz`), `[[INGRESS_CLASS]]` (`nginx`/`traefik`), local host (`[[APP_NAME]].[[ENV]].localhost`), optional `[[JOB_COMMAND]]`, non-secret `config_data` keys, secret key names only (never values), active vs. commented `data_sources.tf` lookups, optional extra local-only providers (`hashicorp/helm`, `hashicorp/local`, `hashicorp/random`, `kreuzwerker/docker`), exact file/environment selection, and collision strategy.

2. **Scaffold Confirmed Files Under `terraform/`** *(if a child resource such as `job.tf` or `ingress.tf` is unselected, omit its variables, wiring, and outputs across `variables.tf`, `main.tf`, and `outputs.tf` so `terraform validate` stays clean)*:
   - **A. Root Module (`terraform/modules/`)**:
     - `versions.tf`: `required_version = ">= 1.6.0"`, `required_providers` with `kubernetes = { source = "hashicorp/kubernetes", version = "~> 2.30" }` (+ confirmed local-only providers only).
     - `providers.tf`: `provider "kubernetes" { config_path = var.kubeconfig_path; config_context = var.kubeconfig_context != "" ? var.kubeconfig_context : null }`.
     - `variables.tf`: Typed variables with descriptions: `environment` (`string`, validated `contains(["dev","stg","prd"], var.environment) || can(regex("^[a-z0-9-]+$", var.environment))`), `app_name` (`string`), `namespace` (`string`), `kubeconfig_path` (`"~/.kube/config"`), `kubeconfig_context` (`""`), `image` (`"[[IMAGE]]"`), `image_pull_policy` (`"IfNotPresent"`), `replicas` (`1`), `container_port` (`8080`), `service_port` (`80`), `service_type` (`"ClusterIP"`, validated `ClusterIP` or `NodePort`), `health_path` (`"/healthz"`), `ready_path` (`"/readyz"`), `enable_ingress` (`true`), `ingress_class` (`"nginx"`), `ingress_host` (`"[[APP_NAME]].localhost"`), `enable_job` (`false`), `job_command` (`list(string)`, `["[[JOB_COMMAND]]"]`), `config_data` (`map(string)`, `{ LOG_LEVEL = "info" }`), `cpu_request` (`"100m"`), `memory_request` (`"128Mi"`), `cpu_limit` (`"500m"`), `memory_limit` (`"512Mi"`), `extra_labels` (`map(string)`, `{}`).
     - `locals.tf`: `name_prefix = "${var.app_name}-${var.environment}"`; `common_labels` merging `{ "app.kubernetes.io/name" = var.app_name, "app.kubernetes.io/instance" = local.name_prefix, "app.kubernetes.io/managed-by" = "terraform", "environment" = var.environment, "deployment.scope" = "local" }` + `var.extra_labels`; `effective_config_data` merging `{ APP_NAME = var.app_name, APP_ENV = var.environment }` + `var.config_data`; `effective_secret_data` merging `{ "[[SECRET_KEY]]" = var.app_secret_placeholder }` + `var.extra_secret_data`.
     - `data_sources.tf`: Commented (or confirmed active) read-only `data "kubernetes_namespace_v1"`, `data "kubernetes_config_map_v1"`, and `data "kubernetes_secret_v1"` local lookups.
     - `secrets.tf`: `app_secret_placeholder` (`string`, `sensitive = true`, default `"[[REPLACE_WITH_LOCAL_SECRET]]"`) and `extra_secret_data` (`map(string)`, `sensitive = true`, default `{}`), with comment noting `TF_VAR_*` or gitignored `*.tfvars` overrides.
     - `main.tf`: `module "kubernetes" { source = "./kubernetes" ... }` passing root inputs plus `labels = local.common_labels`, `config_data = local.effective_config_data`, `secret_data = local.effective_secret_data`.
     - `outputs.tf`: `environment`, `namespace_name`, `service_account_name`, `deployment_name`, `service_name`, `job_name`, `ingress_host`, and `local_access_hint` (`"kubectl port-forward -n ${module.kubernetes.namespace_name} svc/${module.kubernetes.service_name} ${var.service_port}:${var.service_port}"`); mark any sensitive output `sensitive = true`.
   - **B. Local Kubernetes Child Module (`terraform/modules/kubernetes/`)**:
     - `versions.tf`: `required_version = ">= 1.6.0"`, `hashicorp/kubernetes ~> 2.30`.
     - `variables.tf`: Child inputs matching root wiring (`secret_data` marked `sensitive = true`).
     - `namespace.tf`: `kubernetes_namespace_v1 "this"` (`name = var.namespace`, `labels = var.labels`).
     - `configmap.tf`: `kubernetes_config_map_v1 "this"` (`"${var.app_name}-config"`, `namespace = kubernetes_namespace_v1.this.metadata[0].name`, `labels = var.labels`, `data = var.config_data`).
     - `secret.tf`: `kubernetes_secret_v1 "this"` (`"${var.app_name}-secret"`, `namespace`, `labels`, `type = "Opaque"`, `data = var.secret_data`).
     - `service_account.tf`: `kubernetes_service_account_v1 "this"` (`"${var.app_name}-sa"`, `namespace`, `labels`, `automount_service_account_token = false`).
     - `deployment.tf`: `kubernetes_deployment_v1 "this"` (`name = var.app_name`, `namespace`, `labels`, `replicas = var.replicas`, `selector.match_labels = { "app.kubernetes.io/name" = var.app_name }`, `template.metadata.labels = var.labels`, `service_account_name`, pod `security_context` `{ run_as_non_root = true, run_as_user = 1000, fs_group = 1000 }`, container port `http = var.container_port`, container `security_context` `{ allow_privilege_escalation = false, read_only_root_filesystem = true, capabilities { drop = ["ALL"] } }`, `env_from` (`config_map_ref` & `secret_ref`), `liveness_probe` (`http_get` `var.health_path` on `"http"`, `15s`/`20s`), `readiness_probe` (`http_get` `var.ready_path` on `"http"`, `5s`/`10s`), `resources.requests`/`limits`).
     - `job.tf`: `kubernetes_job_v1 "this"` (`count = var.enable_job ? 1 : 0`, `"${var.app_name}-job"`, `wait_for_completion = false`, `backoff_limit = 2`, `ttl_seconds_after_finished = 300`, `restart_policy = "Never"`, `command = var.job_command`, same `service_account_name`, non-root pod/container `security_context`, `env_from`, and `resources`).
     - `service.tf`: `kubernetes_service_v1 "this"` (`"${var.app_name}-svc"`, `type = var.service_type`, `selector = { "app.kubernetes.io/name" = var.app_name }`, TCP port `http`: `var.service_port` -> `target_port = "http"`).
     - `ingress.tf`: `kubernetes_ingress_v1 "this"` (`count = var.enable_ingress ? 1 : 0`, `"${var.app_name}-ingress"`, `ingress_class_name = var.ingress_class`, rule `var.ingress_host` `Prefix` `/` -> `kubernetes_service_v1.this.metadata[0].name:var.service_port`).
     - `outputs.tf`: `namespace_name`, `service_account_name`, `deployment_name`, `service_name`, `job_name` (`var.enable_job ? kubernetes_job_v1.this[0].metadata[0].name : null`), `ingress_host` (`var.enable_ingress ? var.ingress_host : null`).
   - **C. Terragrunt Root & Per-Environment Contexts**:
     - `terraform/terragrunt.hcl`:
       ```hcl
       locals {
         app_name           = "[[APP_NAME]]"
         kubeconfig_path    = "~/.kube/config"
         kubeconfig_context = "[[KUBECONFIG_CONTEXT]]"
       }

       remote_state {
         backend  = "local"
         generate = { path = "backend.tf", if_exists = "overwrite_terragrunt" }
         config   = { path = "${get_parent_terragrunt_dir()}/.state/${path_relative_to_include()}/terraform.tfstate" }
       }

       inputs = {
         app_name           = local.app_name
         kubeconfig_path    = local.kubeconfig_path
         kubeconfig_context = local.kubeconfig_context
       }
       ```
     - `terraform/environment/[[ENV]]/terragrunt.hcl` *(emit confirmed environments: `dev` [`replicas=1`, `LOG_LEVEL="debug"`], `stg` [`replicas=1`, `LOG_LEVEL="info"`], `prd` local simulation [`replicas=2`, `LOG_LEVEL="warn"`], or custom `[[ENV]]`)*:
       ```hcl
       include "root" { path = find_in_parent_folders() }
       terraform { source = "../../modules" }
       locals { environment = "[[ENV]]" }

       inputs = {
         environment            = local.environment
         namespace              = "[[APP_NAME]]-[[ENV]]"
         image                  = "[[IMAGE]]"
         image_pull_policy      = "IfNotPresent"
         replicas               = [[ENV_REPLICAS]]
         container_port         = 8080
         service_port           = 80
         service_type           = "ClusterIP"
         enable_ingress         = true
         ingress_class          = "[[INGRESS_CLASS]]"
         ingress_host           = "[[APP_NAME]].[[ENV]].localhost"
         enable_job             = false
         config_data            = { LOG_LEVEL = "[[ENV_LOG_LEVEL]]" }
         app_secret_placeholder = get_env("TF_VAR_app_secret_placeholder", "[[REPLACE_WITH_LOCAL_SECRET]]")
       }
       ```

3. **Verification**: Confirm 1 concern/resource per file, verify zero cloud providers/backends/annotations and zero real secrets/`.env` reads, run `terraform fmt -check -recursive terraform/` (read-only) if `terraform` is installed, remind user to replace placeholders (`TF_VAR_*` / gitignored `*.tfvars`), exclude state/cache files in `.gitignore`, and ensure a local cluster context is running before local `terragrunt` usage, and report results with zero runtime mutations or Git commits.
