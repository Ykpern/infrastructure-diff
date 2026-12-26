# Infrastructure Change Planner

A change plan can be reviewed before a system is modified. This repository compares two declarative dictionaries and verifies that a reverse plan can reconstruct the starting state.

[![Tests](https://github.com/Ykpern/infrastructure-diff/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/infrastructure-diff/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/infrastructure-diff.git
cd infrastructure-diff
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## One create, one update, one deletion

The desired map adds `api`, removes `old`, updates `db` and leaves `stable` unchanged. The plan applies to an in-memory copy and the reversed plan recovers the original state.

`current` and `desired` map resource identifiers to configuration objects.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "current": {
    "db": {
      "size": 1
    },
    "old": {
      "size": 2
    },
    "stable": {
      "size": 1
    }
  },
  "desired": {
    "db": {
      "size": 2
    },
    "api": {
      "size": 1
    },
    "stable": {
      "size": 1
    }
  }
}
```

- Counts of planned changes: `{"create": 1, "delete": 1, "update": 1}` (`counts`)
- Applied plan equals desired state: `true` (`engineering_analysis.forward_verified`)
- Reverse plan recovered original state: `true` (`engineering_analysis.rollback_verified`)

## Rollback needs the prior value

The core planner classifies creates, changes, deletes and unchanged keys. The independent rollback module produces operations with previous values, applies them to a copy of the state and builds and applies a reverse diff to check equivalence.

A delete or update cannot be reversed from the desired state alone. The rollback representation stores old values and verifies both directions without provisioning external infrastructure.

### Forward and reverse state plans

This chart describes in-memory state mutations only. The module checks both the forward result and restoration from a reverse diff.

```mermaid
flowchart TD
    A["Current and desired configuration maps"] --> B["Compare union of resource keys"]
    B --> C{"Resource difference"}
    C -->|New| D["Create"]
    C -->|Removed| E["Delete and retain previous value"]
    C -->|Changed| F["Update with old and new values"]
    C -->|Equal| G["No operation"]
    D --> H["Collect plan"]
    E --> H
    F --> H
    G --> H
    H --> I["Apply plan to copy of current state"]
    I --> J["Check updated state against desired"]
    J --> K["Record forward verification"]
    I --> L["Diff updated state against original"]
    L --> M["Apply rollback to updated state copy"]
    M --> N["Check restored state against original"]
    N --> O["Record rollback verification"]
```

### Source paths

- [`state_diff.py`](state_diff.py) — Generate infrastructure diff. Code: `plan`.
- [`change_plan.py`](change_plan.py) — Verified change plan (scenario orchestration). Code: `base_run`, `run`.
- [`rollback_plan.py`](rollback_plan.py) — Apply and reverse plan in memory. Code: `diff`, `apply`, `analyze`.

## Try another case

Modify a nested resource, remove one and add another; inspect the forward and rollback plans.

## Check the implementation

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_state_diff.py
python test_change_plan.py
python test_server.py
python test_rollback_plan.py
python test_client.py
python test_batch_runner.py
```

[`test_rollback_plan.py`](test_rollback_plan.py) checks the sample invariants, including:

```python
self.assertTrue(report['forward_verified'])
self.assertTrue(report['rollback_verified'])
```

## Known limitations

No infrastructure provider is contacted and no real resource is modified. Dependency ordering, migrations and irreversible changes are outside the model.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
