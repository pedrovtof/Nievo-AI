---
name: locust
description: "Autonomous, creation-only Locust tests in [[SERVICE_FOLDER]]/locust/ mirroring Postman ([[route_segments]]/[[action_name]]), LoadTestShape (10 -> +250/5s -> 5,000 / 150s), thread-/fork-safe contract/DB-safe common/generators.py, static checks only, zero live HTTP or .env reads."
---

# Locust Per-Endpoint Mass & Load Testing (`locust`)

## Hard Rules
1. **Creation-Only, Zero Execution**: Edit only `[[SERVICE_FOLDER]]/locust/`. Never run `locust`/`curl`/`wget`/HTTP clients/local servers; static checks only (`py_compile`/`ast.parse`/offline asserts).
2. **Autonomous & Selective**: Autonomous (zero confirmation gates) on created/modified/targeted HTTP endpoints; preserve unrelated tests verbatim.
3. **Service-Local Root**: Root `[[SERVICE_FOLDER]]/locust/` beside entrypoint: `.NET` (`Projeto.Exemplo/locust/`, `*.csproj`, `Program.cs`/`Startup.cs`), `Python` (`src/locust/`+`main.py` or `services/[[service]]/locust/`), `Node/TS` (`package.json`), `Go` (`main.go`), `Java` (`pom.xml`).
4. **Zero Root `__init__.py`**: Never create `locust/__init__.py` (PEP 420 avoids PyPI `locust` shadowing); keep helpers in `common/` and add `[[SERVICE_FOLDER]]/locust` (never `[[SERVICE_FOLDER]]`) to `sys.path`.
5. **Stepped Profile**: Pair `StandardMassLoadShape(LoadTestShape)` + `FastHttpUser` + `wait_time = constant_pacing(1.0)` (1 req/s/user): `10` (`0s..<5s`), `+250/5s`, `5,000` peak at `t=100s` (step 20, sustained `100s..150s`), stops at `150s` (`2.5m`), `spawn_rate=250.0`.
6. **Postman Mirror**: Mirror [postman.md](../postman/postman.md) at `[[route_segments]]/[[action_name]]/locustfile.py` (`snake_case`: `create_user_bank`, `delete_user_bank`); zero `/` or HTTP-verb folders (`GET`/`POST`/`PUT`/`PATCH`/`DELETE`); sibling methods share route folder under distinct `[[action_name]]`. OS-safe (Linux/macOS/Windows): omit trailing `{id}`/`:id` in `[[action_name]]`, strip `{}`/`:` mid-path (`/api/v1/users/{user_id}/banks` -> `api/v1/users/user_id/banks/[[action_name]]`), dedup `name.lower()`.
7. **Zero `.env` & Safe Port Discovery**: Never read `.env*`/`mcp_secrets.env`. Port from `launchSettings.json`, `appsettings.Development.json`, `Program.cs`/`Startup.cs`, `docker/compose.yaml`, `docker-compose.yml`, `Makefile`, `package.json`, `pyproject.toml`, `application.yml`, `.env-example`/`env-example.txt`, or defaults (`.NET:5000`, `Python:8000`, `Node/TS:3000`, `Java/Go:8080`). Read `LOCUST_HOST`/`LOCUST_BEARER_TOKEN`/FK pools via `os.getenv(...)`; no hardcoded secrets.
8. **Contract/Validator/DB Generators**: Inspect DTOs, validators (`.NET` FluentValidation `AbstractValidator<T>`/DataAnnotations, Pydantic `Field`/`@field_validator`, Node Zod/Joi/`class-validator`, Java Bean Validation, Go `validator` tags), business rules, Enums, DB schema/migrations/entities (`UNIQUE`, `VARCHAR(N)`/`MaxLength`, `NUMERIC(p,s)`, `NOT NULL`, `CHECK`, `FOREIGN KEY`) before coding `locustfile.py`. Use thread-/fork-safe pure stdlib (`datetime`, `decimal`, `math`, `os`, `random`, `secrets`, `string`, `threading`, `time`, `typing.Sequence`/`TypeVar`, `uuid`; no heavy libs at 5,000 RPS unless requested) with explicit `ValueError` guards to avoid `400`/`422`/DB errors. Never fabricate FK IDs: use `pick_fk_id("LOCUST_[[ENTITY]]_IDS",...)` or pre-seeded/setup records (login vs. registration).
9. **Metrics, Status & Scope**: Set `name="[[METHOD]] [[ROUTE_TEMPLATE]]"` and `catch_response=True` asserting HTTP status. Leave `changelog.md`/commits/PRs to `git-admin`.

## Canonical Layout
```text
[[SERVICE_FOLDER]]/locust/  # NO __init__.py
  requirements.txt | README.md | locustfile.py  # deps, CLI/envs, aggregator
  common/{__init__,config,shape,generators}.py
  api/v1/banks/{create_user_bank,delete_user_bank}/locustfile.py
```

## Shared Core Contracts
- `requirements.txt`: `locust>=2.32.0,<3.0.0` | `common/__init__.py`: docstring only.
- `common/config.py`: `DEFAULT_BASE_HOST = "http://localhost:[[PORT]]"`, `DEFAULT_TOKEN_PLACEHOLDER = "[[SEU_TOKEN_JWT]]"`; `_parse_positive_int_env(name: str, default: int) -> int` (unset/blank -> `default`; non-integer or `< 1` -> `ValueError`); `get_base_host() -> str` (`LOCUST_HOST` stripped or default, `.rstrip("/")`), `build_default_headers(require_auth: bool = True) -> dict[str, str]` (`Accept`+`Content-Type: application/json`, +`Authorization: Bearer {(os.getenv("LOCUST_BEARER_TOKEN") or "").strip() or DEFAULT_TOKEN_PLACEHOLDER}` if `require_auth`), `get_default_page() -> int` (`_parse_positive_int_env("LOCUST_DEFAULT_PAGE", 1)`), `get_default_page_size() -> int` (`_parse_positive_int_env("LOCUST_DEFAULT_PAGE_SIZE", 10)`), `get_default_resource_id() -> str` (`(os.getenv("LOCUST_RESOURCE_ID") or "").strip() or "1"`).

### `common/shape.py`
```python
from __future__ import annotations
from locust import LoadTestShape
class StandardMassLoadShape(LoadTestShape):
    INITIAL_USERS: int = 10
    STEP_INCREMENT: int = 250
    STEP_INTERVAL_SECONDS: int = 5
    MAX_USERS: int = 5000
    TOTAL_DURATION_SECONDS: int = 150
    def tick(self) -> tuple[int, float] | None:
        t = self.get_run_time()
        return None if t >= self.TOTAL_DURATION_SECONDS else (min(self.MAX_USERS, self.INITIAL_USERS + int(t // self.STEP_INTERVAL_SECONDS) * self.STEP_INCREMENT), float(self.STEP_INCREMENT))
```

### `common/generators.py`
Implement only needed service helpers (non-destructive; thread-/fork-safe pure stdlib, Rule 8). All input guards raise `ValueError`; never rely on unprotected `itertools.count` or global `random.*` state:
- **Thread- & fork-safe PRNG (`_rng()`)**: `_TLS = threading.local()`; `_rng() -> random.Random` caches a per-thread `random.Random(secrets.randbits(64))` + `os.getpid()` on `_TLS` and re-seeds whenever uninitialized or `os.getpid()` changes (safe for gevent, OS threads, free-threaded Python, and forked `--processes N` workers). All randomized helpers use `_rng()`.
- **Locked, fork-safe LCG (`_next_lcg(kind, step, mod)`)**: `_SEQ_LOCK = threading.Lock()` guards `_SEQ_PID`, per-`kind` monotonic counter, and lazy per-PID CSPRNG seeds (`_CPF_SEED = secrets.randbelow(10**9)`, `_CPF_STEP = 265_443_577` coprime `10**9`; `_CNPJ_SEED = secrets.randbelow(10**8)`, `_CNPJ_STEP = 26_544_357` coprime `10**8`), clearing/re-seeding whenever `os.getpid()` changes; returns `(seed + n * step) % mod`.
- **Lock-free `uclamp(p, sep, b)` & shared helpers**: Guard `b >= 6` (`ValueError`); `core = f"{time.time_ns():x}{uuid4().hex[:8]}"` (24 lowercase hex chars, zero shared counter/punctuation); filter `str(p or "")` to allowed chars and strip leading/trailing `sep`/`-`/`_`/`.` -> `clean`; compute `avail = b - len(core) - 1`; if `clean` and `avail >= 1` and `(head := clean[:avail].rstrip(f"{sep}-_."))`: return `f"{head}{sep}{core}"` (strictly `<= b`), else `core[-b:]` (strictly `<= b`, pure hex, zero leading punctuation). Constants/helpers: `_BR_DDDS=("11","21","31","41","51","61","71","81","85","91")`; ASCII `_FIRST_NAMES`/`_LAST_NAMES`; `_mod11(d,w)` (`r=sum(x*y)%11; 0 if r<2 else 11-r`); `_sub_years(ref,y)` (Feb 29->28).

|Exact Signature|Algorithm, `ValueError` Guards & Edge-Cases|
|:--|:--|
|`generate_cpf(formatted: bool = False) -> str`|Loop `f"{_next_lcg('cpf',_CPF_STEP,10**9):09d}"`; `_mod11` 10..2, 11..2; reject `len(set(d))==1`; 11d or `XXX.XXX.XXX-XX`.|
|`generate_cnpj(formatted: bool = False) -> str`|Loop `f"{_next_lcg('cnpj',_CNPJ_STEP,10**8):08d}0001"`; `_mod11` (5..2,9..2), (6..2,9..2); reject `len(set(d))==1`; 14d or `XX.XXX.XXX/XXXX-XX`.|
|`generate_email(prefix: str = "load", domain: str = "loadtest.example.com", max_length: int = 100) -> str`|Guard `isinstance(domain,str)`, `d=domain.strip().lower()`, non-empty, `"@"` not in `d`, no whitespace in `d`, `b=max_length-len(d)-1>=6`; `uclamp`(ASCII alnum-lower `prefix`,".",`b`)+`@{d}`.|
|`generate_full_name(min_length: int = 5, max_length: int = 80) -> str`|Guard `min_length>=1` & `max_length>=min_length`; `_rng()` ASCII first+" "+last, extend/pad lower to `min_length`, slice `max_length`, trailing `" "`->`_rng()` lower, re-pad `<min_length`.|
|`generate_password(min_length: int = 12, max_length: int = 20, require_upper: bool = True, require_lower: bool = True, require_digit: bool = True, require_special: bool = True, special_chars: str = "!@#$%^&*") -> str`|Guard `require_special and not special_chars`, `max_length<min_length`, `min_length<max(1,len(sets))`; `_rng()` >=1/enabled class, fill `randint(min,max)` (fallback `ascii_letters+digits`), `shuffle`; reuse for `confirmPassword`.|
|`generate_phone(country_code: str = "55", formatted: bool = False, include_plus: bool = False) -> str`|Digits-only `cc`; `_rng()` `_BR_DDDS`+`9{1000..9999}{1000..9999}`; formatted `+CC (DDD) 9XXXX-XXXX`/`(DDD) 9XXXX-XXXX`, else digits or `+CC...` (`include_plus` & `cc`).|
|`generate_date_of_birth(min_age: int = 18, max_age: int = 75) -> str`|Guard `min_age>=0` & `max_age>=min_age`; UTC `today`, `hi=_sub_years(today,min_age)-1d`, `lo=min(hi,_sub_years(today,max_age)+1d)`, `_rng().randint(0,(hi-lo).days)`; ISO `YYYY-MM-DD`.|
|`generate_decimal(min_value: float = 1.0, max_value: float = 1000.0, scale: int = 2) -> float`|Guard `scale>=0`, `math.isfinite(min_value)` & `math.isfinite(max_value)` (prevents `InvalidOperation`), `max_value>=min_value`; `Decimal.quantize(1\|1e-{scale}, ROUND_HALF_UP)` on `_rng().uniform(min,max)`, clamp bounds; `float`.|
|`generate_enum_value(allowed_values: Sequence[T]) -> T`|Guard non-empty `allowed_values`; `_rng().choice(allowed_values)`.|
|`generate_unique_code(prefix: str = "REF", max_length: int = 32) -> str`|Guard `max_length>=6`; `uclamp`(ASCII alnum/`_`/`-` `prefix`,"-",`max_length`).|
|`pick_fk_id(env_var: str, fallback_ids: Sequence[str] = ("1",)) -> str`|CSV `os.getenv(env_var,"")` (strip blanks), fallback stripped non-blank `fallback_ids`, guard non-empty pool; `_rng().choice`.|

## Skeletons (`locustfile.py` & `README.md`)
Per-endpoint `[[route_segments]]/[[action_name]]/locustfile.py`:
```python
from __future__ import annotations
from pathlib import Path
import sys
from locust import FastHttpUser, constant_pacing, tag, task
_R = next(p for p in Path(__file__).resolve().parents if (p / "common").is_dir())
if str(_R) not in sys.path: sys.path.insert(0, str(_R))
from common.config import build_default_headers, get_base_host  # noqa: E402
from common.generators import generate_cpf, generate_email, generate_password  # noqa: E402
from common.shape import StandardMassLoadShape  # noqa: E402
def build_[[action_name]]_payload() -> dict[str, object]:
    pwd = generate_password(10, 20)
    return {"cpf": generate_cpf(), "email": generate_email("user", max_length=100), "password": pwd}  # +confirmPassword/pick_fk_id
class [[ActionPascalCase]]User(FastHttpUser):
    host, wait_time = get_base_host(), constant_pacing(1.0)
    @tag("[[action_name]]")
    @task
    def execute_[[action_name]](self) -> None:
        with self.client.post("[[ROUTE_TEMPLATE]]", headers=build_default_headers(False), json=build_[[action_name]]_payload(), name="[[METHOD]] [[ROUTE_TEMPLATE]]", catch_response=True) as r:
            r.success() if r.status_code in (200, 201) else r.failure(f"Status {r.status_code}: {r.text[:200]}")
class MassLoadShape(StandardMassLoadShape): pass
```
*(Adapt verb `get`/`post`/`put`/`patch`/`delete`, `require_auth`, params/payload, status `(200,201,204)`; use `pick_fk_id`/setup for login/FKs.)*

Aggregator `[[SERVICE_FOLDER]]/locust/locustfile.py`:
```python
from __future__ import annotations
from pathlib import Path
import sys
if (_R := str(Path(__file__).resolve().parent)) not in sys.path: sys.path.insert(0, _R)
from common.shape import StandardMassLoadShape  # noqa: E402
from [[route_import_path]].[[action_name]].locustfile import [[ActionPascalCase]]User  # noqa: E402
class ServiceMassLoadShape(StandardMassLoadShape): pass
__all__ = ["ServiceMassLoadShape", "[[ActionPascalCase]]User"]
```
- **`README.md`** (`L=[[SERVICE_FOLDER]]/locust`, `H=http://localhost:[[PORT]]`, doc only): `pip install -r $L/requirements.txt`; `locust -f $L/[[route_segments]]/[[action_name]]/locustfile.py --headless --host $H`; `locust -f $L/locustfile.py --headless --tags [[action_name]] --host $H`; envs `LOCUST_HOST`, `LOCUST_BEARER_TOKEN`, `LOCUST_DEFAULT_PAGE`, `LOCUST_DEFAULT_PAGE_SIZE`, `LOCUST_RESOURCE_ID`, `LOCUST_[[ENTITY]]_IDS="1,2,3"`; `10->+250/5s->5,000` (`150s`/`2.5m`).

## Execution Protocol
1. **Inspect**: Check diff, routes, DTOs, validators, Enums, DB schema/migrations, safe port configs (Rules 7–8).
2. **Resolve**: Map `[[SERVICE_FOLDER]]/locust/` & endpoints to `[[route_segments]]/[[action_name]]` (Rules 3, 6).
3. **Core**: Create missing `requirements.txt` & `common/{__init__,config,shape,generators}.py` (needed helpers only, non-destructive); confirm no `locust/__init__.py` (Rule 4).
4. **Tests**: Author `build_[[action_name]]_payload()` + `locustfile.py`, merge into aggregator, update `README.md` (Rules 2, 5, 9).
5. **Verify & Stop**: Run **one** combined `python3` command (`py_compile` all `.py` under `locust/` + assert `not os.path.exists("[[SERVICE_FOLDER]]/locust/__init__.py")`, `StandardMassLoadShape` ticks `t=0/100/150`, `common/config.py` positive-int env validation, and `common/generators.py` invariants: `concurrent.futures.ThreadPoolExecutor` zero-collision concurrency for `generate_cpf`/`generate_cnpj`/`generate_email`/`generate_unique_code`, Mod-11, password classes, strict `len <= max_length` & zero leading punctuation with long prefixes/small `max_length`, FK fallback, and `ValueError` guards). **Stop** without running `locust`/live HTTP; report results.
