---
name: locust
description: "Autonomous, creation-only Locust mass and load test generator under [[SERVICE_FOLDER]]/locust/ mirroring Postman's per-endpoint hierarchy ([[route_segments]] -> [[action_name]]), enforcing a stepped LoadTestShape starting at 10 calls and ramping +250 every 5 seconds up to 5,000 over 2.5 minutes (150s), with static syntax verification, zero live HTTP execution, and zero .env reads."
---

# Locust Per-Endpoint Mass & Load Testing (`locust`)

## Hard Rules
1. **Creation-Only, Zero Live Execution**: Only create/update files under `[[SERVICE_FOLDER]]/locust/`. **Never** run `locust`, `curl`, `wget`, HTTP clients, or start local servers. Verify generated files strictly via static syntax and shape checks (`python3 -m py_compile` / `ast.parse`).
2. **Autonomous & Selective (Zero Confirmation Gates)**: Run autonomously whenever HTTP endpoints are created or modified (or when explicitly targeted). Never pause for confirmation before scaffolding `[[SERVICE_FOLDER]]/locust/`, and preserve unrelated existing endpoint tests verbatim.
3. **Service-Local Root (`[[SERVICE_FOLDER]]/locust/`)**: Always resolve `[[SERVICE_FOLDER]]` to the directory containing the target HTTP service entrypoint or project file:
   - `.NET`: `Projeto.Exemplo/locust/` alongside `Projeto.Exemplo.csproj`, `Program.cs`, or `Startup.cs`
   - `Python`: `src/locust/` alongside `main.py` (or `services/[[service]]/locust/`)
   - `Node/TS / Go / Java`: `[[SERVICE_FOLDER]]/locust/` alongside `package.json` / `main.go` / `pom.xml`
4. **Never Shadow PyPI `locust` (Zero Root `__init__.py`)**: **Never** create `[[SERVICE_FOLDER]]/locust/__init__.py`. Omitting it guarantees Python PEP 420 resolves `from locust import ...` to the installed PyPI `locust` package rather than the local `locust/` directory. Keep shared helpers inside `[[SERVICE_FOLDER]]/locust/common/` (`__init__.py`, `config.py`, `shape.py`) and insert `[[SERVICE_FOLDER]]/locust` (never `[[SERVICE_FOLDER]]`) into `sys.path`.
5. **Mandatory 5,000-Call Stepped Mass Profile (`StandardMassLoadShape`)**: Every endpoint test and service aggregator **must** attach `StandardMassLoadShape(LoadTestShape)` paired with `FastHttpUser` and `wait_time = constant_pacing(1.0)` so each active user targets 1 request per second:
   - `INITIAL_USERS = 10` (0s to < 5s)
   - `STEP_INCREMENT = 250`
   - `STEP_INTERVAL_SECONDS = 5`
   - `MAX_USERS = 5000` (reached at `t = 100s` on step 20: `min(5000, 10 + 20 * 250) = 5000`, sustained from `100s` to `150s`)
   - `TOTAL_DURATION_SECONDS = 150` (`2.5` minutes; `tick()` returns `None` when `run_time >= 150`)
   - `spawn_rate = 250` (`float(STEP_INCREMENT)`) so every 5-second step reaches its target concurrency within the step window.
6. **One Dedicated Test per Endpoint (Mirroring Postman)**: Mirror [postman.md](../postman/postman.md) directly under `[[SERVICE_FOLDER]]/locust/`:
   - Path: `[[SERVICE_FOLDER]]/locust/[[route_segments]]/[[action_name]]/locustfile.py` (`[[action_name]]` in `snake_case`, e.g., `create_user_bank`, `delete_user_bank`).
   - Zero `/` in any folder name and zero HTTP-verb folders (`GET`/`POST`/`PUT`/`PATCH`/`DELETE`); sibling HTTP methods on the same resource share the route folder under distinct `[[action_name]]` subfolders.
   - Make route segments filesystem-safe on Linux/macOS/Windows: omit trailing `{id}`/`:id` resource-param segments already represented by `[[action_name]]`, and strip `{}`/`:` on mid-path param segments (e.g., `/api/v1/users/{user_id}/banks` -> `api/v1/users/user_id/banks/[[action_name]]`).
   - Deduplicate existing folders case-insensitively (`name.lower()`).
7. **Zero `.env` Reads & Safe Port/Auth Discovery**: Never read `.env*` or `mcp_secrets.env`. Discover default localhost ports solely from safe config files (`launchSettings.json`, `appsettings.Development.json`, `Program.cs`/`Startup.cs`, `docker/compose.yaml`, `docker-compose.yml`, `Makefile`, `package.json`, `pyproject.toml`, `application.yml`, `.env-example`/`env-example.txt`) or stack defaults (`.NET: 5000`, `Python: 8000`, `Node/TS: 3000`, `Java/Go: 8080`). Read `LOCUST_HOST` and `LOCUST_BEARER_TOKEN` from process environment at runtime only (`os.getenv(...)`); never hardcode real tokens or credentials.
8. **Mass-Safe Payloads, Grouped Metrics & No Git Commits**: Rotate unique synthetic values per request (`uuid.uuid4().hex`) for unique or non-idempotent fields (`email`, `cpf`, `username`, `externalId`, `idempotencyKey`), pass explicit `name="[[METHOD]] [[ROUTE_TEMPLATE]]"` + `catch_response=True` validating expected HTTP status codes, and leave `changelog.md`, commits, and PRs to `git-admin`.

---

## Canonical Directory Layout

### .NET Example (`Projeto.Exemplo/`)
```text
Projeto.Exemplo/
├── Program.cs
├── Projeto.Exemplo.csproj
└── locust/                                   # Never add locust/__init__.py
    ├── requirements.txt
    ├── README.md
    ├── locustfile.py                         # Aggregator importing all endpoint users + shape
    ├── common/
    │   ├── __init__.py
    │   ├── config.py
    │   └── shape.py
    └── api/
        └── v1/
            └── banks/
                ├── create_user_bank/
                │   └── locustfile.py         # Standalone per-endpoint mass test
                └── delete_user_bank/
                    └── locustfile.py         # Standalone per-endpoint mass test
```

### Python Example (`src/`)
```text
src/
├── main.py
└── locust/                                   # Never add locust/__init__.py
    ├── requirements.txt
    ├── README.md
    ├── locustfile.py
    ├── common/
    │   ├── __init__.py
    │   ├── config.py
    │   └── shape.py
    └── api/
        └── v1/
            └── users/
                └── create_user/
                    └── locustfile.py
```

---

## Reference Templates

### 1. `[[SERVICE_FOLDER]]/locust/requirements.txt`
```text
locust>=2.32.0,<3.0.0
```

### 2. `[[SERVICE_FOLDER]]/locust/common/__init__.py`
```python
"""Shared configuration and load-shape helpers for service Locust tests."""
```

### 3. `[[SERVICE_FOLDER]]/locust/common/config.py`
```python
"""Runtime configuration helpers for service-local Locust mass tests."""

from __future__ import annotations

import os


DEFAULT_BASE_HOST = "http://localhost:[[PORT]]"
DEFAULT_TOKEN_PLACEHOLDER = "[[SEU_TOKEN_JWT]]"


def get_base_host() -> str:
    """Return the target service base URL without a trailing slash."""
    return os.getenv("LOCUST_HOST", DEFAULT_BASE_HOST).rstrip("/")


def build_default_headers(require_auth: bool = True) -> dict[str, str]:
    """Build standard JSON request headers and optional Bearer token."""
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    if require_auth:
        token = os.getenv("LOCUST_BEARER_TOKEN", DEFAULT_TOKEN_PLACEHOLDER)
        headers["Authorization"] = f"Bearer {token}"
    return headers


def get_default_page() -> int:
    """Return the default pagination page index."""
    return int(os.getenv("LOCUST_DEFAULT_PAGE", "1"))


def get_default_page_size() -> int:
    """Return the default pagination page size."""
    return int(os.getenv("LOCUST_DEFAULT_PAGE_SIZE", "10"))


def get_default_resource_id() -> str:
    """Return a default resource identifier for parameterized routes."""
    return os.getenv("LOCUST_RESOURCE_ID", "1")
```

### 4. `[[SERVICE_FOLDER]]/locust/common/shape.py`
```python
"""Stepped load profile for NIEVO 5,000-call endpoint mass tests."""

from __future__ import annotations

from locust import LoadTestShape


class StandardMassLoadShape(LoadTestShape):
    """Ramp load from 10 calls by +250 every 5s up to 5,000 over 2.5 minutes."""

    INITIAL_USERS: int = 10
    STEP_INCREMENT: int = 250
    STEP_INTERVAL_SECONDS: int = 5
    MAX_USERS: int = 5000
    TOTAL_DURATION_SECONDS: int = 150  # 2.5 minutes

    def tick(self) -> tuple[int, float] | None:
        """Compute target active users and spawn rate for the current elapsed time."""
        run_time = self.get_run_time()
        if run_time >= self.TOTAL_DURATION_SECONDS:
            return None

        current_step = int(run_time // self.STEP_INTERVAL_SECONDS)
        target_users = min(
            self.MAX_USERS,
            self.INITIAL_USERS + (current_step * self.STEP_INCREMENT),
        )
        spawn_rate = float(self.STEP_INCREMENT)
        return target_users, spawn_rate
```

### 5. Per-Endpoint Standalone `[[SERVICE_FOLDER]]/locust/[[route_segments]]/[[action_name]]/locustfile.py`
```python
"""Standalone Locust mass test for [[METHOD]] [[ROUTE_TEMPLATE]] ([[action_name]])."""

from __future__ import annotations

from pathlib import Path
import sys
import uuid

from locust import FastHttpUser, constant_pacing, tag, task


def _find_locust_root() -> Path:
    """Locate [[SERVICE_FOLDER]]/locust by walking ancestors for common/."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "common").is_dir():
            return parent
    raise RuntimeError("Could not locate service locust root containing common/.")


_LOCUST_ROOT = _find_locust_root()
if str(_LOCUST_ROOT) not in sys.path:
    sys.path.insert(0, str(_LOCUST_ROOT))

from common.config import build_default_headers, get_base_host  # noqa: E402
from common.shape import StandardMassLoadShape  # noqa: E402


class [[ActionPascalCase]]User(FastHttpUser):
    """Mass load user targeting [[METHOD]] [[ROUTE_TEMPLATE]]."""

    host = get_base_host()
    wait_time = constant_pacing(1.0)

    @tag("[[action_name]]")
    @task
    def execute_[[action_name]](self) -> None:
        """Send one mass-safe request and verify the expected HTTP status."""
        unique_suffix = uuid.uuid4().hex[:12]
        payload = {
            # Populate literal contract fields; rotate unique fields with unique_suffix.
            "referenceId": unique_suffix,
        }
        with self.client.post(
            "[[ROUTE_TEMPLATE]]",
            headers=build_default_headers(require_auth=True),
            json=payload,
            name="[[METHOD]] [[ROUTE_TEMPLATE]]",
            catch_response=True,
        ) as response:
            if response.status_code in (200, 201):
                response.success()
            else:
                response.failure(f"Unexpected status {response.status_code}: {response.text[:200]}")


class MassLoadShape(StandardMassLoadShape):
    """Attach the mandatory 10 -> +250/5s -> 5,000 (2.5m) stepped load shape."""
```

*(Adapt `self.client.get` / `post` / `put` / `patch` / `delete` and expected status codes `(200, 201, 204)` to match the endpoint contract. For parameterized path/query routes, pass `name="[[METHOD]] [[ROUTE_TEMPLATE]]"` so Locust aggregates metrics per endpoint template.)*

### 6. Service-Level Aggregator `[[SERVICE_FOLDER]]/locust/locustfile.py`
```python
"""Service-wide Locust entrypoint re-exporting all per-endpoint mass test users."""

from __future__ import annotations

from pathlib import Path
import sys

_LOCUST_ROOT = Path(__file__).resolve().parent
if str(_LOCUST_ROOT) not in sys.path:
    sys.path.insert(0, str(_LOCUST_ROOT))

from common.shape import StandardMassLoadShape  # noqa: E402
from [[route_import_path]].[[action_name]].locustfile import (  # noqa: E402
    [[ActionPascalCase]]User,
)


class ServiceMassLoadShape(StandardMassLoadShape):
    """Shared 10 -> +250/5s -> 5,000 (2.5m) stepped shape for aggregated runs."""


__all__ = [
    "ServiceMassLoadShape",
    "[[ActionPascalCase]]User",
]
```

### 7. `[[SERVICE_FOLDER]]/locust/README.md`
Document exact headless commands (never executed by the agent):
- Install: `pip install -r [[SERVICE_FOLDER]]/locust/requirements.txt`
- Single endpoint: `locust -f [[SERVICE_FOLDER]]/locust/[[route_segments]]/[[action_name]]/locustfile.py --headless --host http://localhost:[[PORT]]`
- Service-wide or tag-filtered: `locust -f [[SERVICE_FOLDER]]/locust/locustfile.py --headless --tags [[action_name]] --host http://localhost:[[PORT]]`
- Load profile summary: `10` initial calls -> `+250` every `5s` -> `5,000` peak (`t = 100s` to `150s`), `150s` (`2.5 min`) total duration.

---

## Execution Protocol
1. **Inspect**: Check git diff, service project structure (`*.csproj`, `Program.cs`/`Startup.cs`, `main.py`, routers/controllers), Request/Response DTOs, and safe config files for the localhost port (never `.env*` / `mcp_secrets.env`).
2. **Resolve Service & Endpoint Paths**: Locate `[[SERVICE_FOLDER]]/locust/` and map each changed/target endpoint to `[[route_segments]]/[[action_name]]` (`snake_case`, zero `/`, zero HTTP-verb folders, case-insensitive folder deduplication).
3. **Scaffold Shared Core Safely**: Create `requirements.txt`, `common/__init__.py`, `common/config.py`, and `common/shape.py` if missing; confirm `[[SERVICE_FOLDER]]/locust/__init__.py` does **not** exist.
4. **Create / Update Per-Endpoint Tests & Aggregator**: Write or selectively update each endpoint's `locustfile.py` (with mass-safe synthetic inputs and `StandardMassLoadShape`), merge into `[[SERVICE_FOLDER]]/locust/locustfile.py` without removing unrelated endpoints, and update `[[SERVICE_FOLDER]]/locust/README.md`.
5. **Static Verification & Stop**: Run `python3 -m py_compile` on every `.py` file under `[[SERVICE_FOLDER]]/locust/` and assert `not os.path.exists("[[SERVICE_FOLDER]]/locust/__init__.py")` plus `StandardMassLoadShape` parameters (`10`, `250`, `5`, `5000`, `150`). **Stop** without running `locust` or any HTTP request, and report created/updated files and verified shape parameters.
