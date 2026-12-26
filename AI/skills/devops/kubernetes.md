---
name: kubernetes
description: "Interactive Kubernetes manifest generator under kubernetes/: scaffolds one dedicated YAML file per resource (namespace, configmap, secret, serviceaccount, role, rolebinding, storage, pod, deployment, service, ingress, networkpolicy) plus kustomization.yaml entrypoint, with placeholder-only secrets, least-privilege defaults, and zero .env reads."
---

# Kubernetes Manifest Scaffolding (`kubernetes`)

## Hard Rules

1. **One Resource Per File Under `kubernetes/`**: Every Kubernetes resource MUST live in its own YAML file inside `kubernetes/` (`namespace.yaml`, `configmap.yaml`, `secret.yaml`, `serviceaccount.yaml`, `role.yaml`, `rolebinding.yaml`, `storage.yaml`, `pod.yaml`, `deployment.yaml`, `service.yaml`, `ingress.yaml`, `networkpolicy.yaml`) plus `kubernetes/kustomization.yaml` listing **only** generated resource files.
2. **Interactive Discovery & Collision Protection**: Read-only inspect `kubernetes/*.{yaml,yml}` (`kind:`, `metadata.name:`) and non-secret repo hints (`DockerFile`/`Dockerfile`, `docker-bake.hcl`, `*env*example*`, `package.json`, `*.csproj`, `pyproject.toml`) first. Confirm workload parameters, exact resource subset (explicitly confirming whether standalone/diagnostic `pod.yaml` is needed alongside `deployment.yaml`), and collision strategy (`preserve`, `merge/update`, `replace`); never silently overwrite existing non-empty files.
3. **Zero `.env` Reads & Placeholder-Only Secrets**: Never read, print, or edit `.env`, `.env.*`, or `mcp_secrets.env`. `kubernetes/secret.yaml` MUST emit only `[[REPLACE_WITH_SECRET_VALUE]]` placeholders under `stringData:` (never real or base64-encoded secrets) with a comment recommending External Secrets Operator, Sealed Secrets, or CI/CD injection.
4. **Production-Safe Baselines & Consistent Labels**: Apply `app.kubernetes.io/name: [[APP_NAME]]` and `metadata.namespace: [[NAMESPACE]]` across all namespaced resources. `Deployment` and `Pod` MUST enforce pod `securityContext` (`runAsNonRoot: true`, `runAsUser: 1000`, `fsGroup: 1000`), container `securityContext` (`allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`), `resources.requests`/`limits`, and `ServiceAccount` `automountServiceAccountToken: false`. `Deployment` MUST include `livenessProbe` and `readinessProbe`. `Role` and `NetworkPolicy` MUST use least-privilege defaults (no `*` wildcards unless confirmed).
5. **No Cluster Mutations or Git Commits**: Never run `kubectl apply`, `kubectl delete`, or Git commits/PRs (`git-admin`).

---

## Execution Protocol

1. **Pre-Flight & Interactive Gate** (Hard Rules 1–2): Present existing `kubernetes/` files and confirm missing parameters:
   - `[[APP_NAME]]` (RFC 1123 lowercase), `[[NAMESPACE]]`, `[[IMAGE]]`, `[[CONTAINER_PORT]]`, `[[SERVICE_PORT]]`, `[[REPLICAS]]` (default `2`), `[[HEALTH_PATH]]` (`/healthz`), `[[READY_PATH]]` (`/readyz`).
   - Conditional: `[[INGRESS_HOST]]`, `[[INGRESS_CLASS]]`, TLS secret (`[[APP_NAME]]-tls`), `[[INGRESS_NAMESPACE]]`; `[[STORAGE_SIZE]]`, `[[STORAGE_CLASS]]`, `[[MOUNT_PATH]]`; non-secret ConfigMap keys + secret key names only (never values); least-privilege RBAC `apiGroups`/`resources`/`verbs`; resource subset + collision strategy.

2. **Scaffold Confirmed Resource Files Under `kubernetes/`** (`mkdir -p kubernetes`, `[[PLACEHOLDER]]` tokens only):
   - **`namespace.yaml`** (`v1`, `Namespace`): `metadata.name: [[NAMESPACE]]`, labels `app.kubernetes.io/name: [[APP_NAME]]`, `app.kubernetes.io/managed-by: kustomize`.
   - **`configmap.yaml`** (`v1`, `ConfigMap`, `[[APP_NAME]]-config`): `data` with `APP_ENV: "[[APP_ENV]]"`, `LOG_LEVEL: "[[LOG_LEVEL]]"`, `[[CONFIG_KEY]]: "[[CONFIG_VALUE]]"`.
   - **`secret.yaml`** (`v1`, `Secret`, `[[APP_NAME]]-secret`): `type: Opaque`, `stringData: { [[SECRET_KEY]]: "[[REPLACE_WITH_SECRET_VALUE]]" }` + Hard Rule 3 comment.
   - **`serviceaccount.yaml`** (`v1`, `ServiceAccount`, `[[APP_NAME]]-sa`): `automountServiceAccountToken: false`.
   - **`role.yaml`** (`rbac.authorization.k8s.io/v1`, `Role`, `[[APP_NAME]]-role`): explicit least-privilege `rules` (`apiGroups: [""]`, `resources: ["[[RBAC_RESOURCE]]"]`, `verbs: ["get", "list", "watch"]`, no `*`).
   - **`rolebinding.yaml`** (`rbac.authorization.k8s.io/v1`, `RoleBinding`, `[[APP_NAME]]-rolebinding`): binds `Role/[[APP_NAME]]-role` to `ServiceAccount/[[APP_NAME]]-sa` in `[[NAMESPACE]]`.
   - **`storage.yaml`** (`v1`, `PersistentVolumeClaim`, `[[APP_NAME]]-data`): `accessModes: [ReadWriteOnce]`, `storageClassName: [[STORAGE_CLASS]]`, `resources.requests.storage: [[STORAGE_SIZE]]`.
   - **`pod.yaml`** (`v1`, `Pod`, `[[APP_NAME]]-pod`): comment noting standalone/diagnostic use; `serviceAccountName: [[APP_NAME]]-sa`, `restartPolicy: Never`, Hard Rule 4 pod/container `securityContext`, container `[[APP_NAME]]` with `image: [[IMAGE]]` (`imagePullPolicy: IfNotPresent`), port `http: [[CONTAINER_PORT]]`, `envFrom` (`configMapRef` `[[APP_NAME]]-config` + `secretRef` `[[APP_NAME]]-secret`), `resources` (`100m`/`128Mi` requests, `500m`/`256Mi` limits).
   - **`deployment.yaml`** (`apps/v1`, `Deployment`, `[[APP_NAME]]`): `replicas: [[REPLICAS]]`, `selector.matchLabels` + `template.metadata.labels` (`app.kubernetes.io/name: [[APP_NAME]]`), `serviceAccountName: [[APP_NAME]]-sa`, Hard Rule 4 pod/container `securityContext`, `image: [[IMAGE]]` (`IfNotPresent`), port `http: [[CONTAINER_PORT]]`, `envFrom` (`[[APP_NAME]]-config` + `[[APP_NAME]]-secret`), `livenessProbe` (`httpGet` `[[HEALTH_PATH]]` on `http`, `initialDelaySeconds: 15`, `periodSeconds: 20`), `readinessProbe` (`httpGet` `[[READY_PATH]]` on `http`, `initialDelaySeconds: 5`, `periodSeconds: 10`), `resources` (`100m`/`128Mi` requests, `500m`/`512Mi` limits), and PVC `volumeMounts`/`volumes` (`data` -> `[[APP_NAME]]-data` at `[[MOUNT_PATH]]`, active when `storage.yaml` is generated or commented otherwise).
   - **`service.yaml`** (`v1`, `Service`, `[[APP_NAME]]-svc`): `type: ClusterIP`, selector `app.kubernetes.io/name: [[APP_NAME]]`, TCP port `http` (`port: [[SERVICE_PORT]]`, `targetPort: http`).
   - **`ingress.yaml`** (`networking.k8s.io/v1`, `Ingress`, `[[APP_NAME]]-ingress`): `ingressClassName: [[INGRESS_CLASS]]`, `tls` (`hosts: [[[INGRESS_HOST]]]`, `secretName: [[APP_NAME]]-tls`), rule `[[INGRESS_HOST]]` `Prefix` `/` -> `[[APP_NAME]]-svc:[[SERVICE_PORT]]`.
   - **`networkpolicy.yaml`** (`networking.k8s.io/v1`, `NetworkPolicy`, `[[APP_NAME]]-netpol`): `podSelector` (`app.kubernetes.io/name: [[APP_NAME]]`), `policyTypes: [Ingress, Egress]`, `ingress` from `namespaceSelector` (`kubernetes.io/metadata.name: [[INGRESS_NAMESPACE]]`) on TCP `[[CONTAINER_PORT]]`, `egress` to `kube-system` + `podSelector` (`k8s-app: kube-dns`) on UDP/TCP `53` (+ comment for explicit DB/API egress).
   - **`kustomization.yaml`** (`kustomize.config.k8s.io/v1beta1`, `Kustomization`): `namespace: [[NAMESPACE]]`, `resources:` listing **only** generated files so `kubectl kustomize kubernetes/` resolves cleanly.

3. **Verification**: Confirm 1 resource per file and exact `kustomization.yaml` entries, validate YAML syntax via PyYAML (if available), run client-side `kubectl kustomize kubernetes/ >/dev/null` (if `kubectl` is installed), verify placeholder-only `secret.yaml` and zero `.env` reads, remind user to replace placeholders and configure external secret injection before deploying, and report results with zero cluster mutations or Git commits.
