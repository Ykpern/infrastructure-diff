# Infrastructure Change Planner

[![Tests](https://github.com/Ykpern/infrastructure-diff/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/infrastructure-diff/actions/workflows/tests.yml)

A change plan can be reviewed before a system is modified. This repository compares two declarative dictionaries and verifies that a reverse plan can reconstruct the starting state.

## How it works

The core planner classifies creates, changes, deletes and unchanged keys. The independent rollback module produces operations with previous values, applies them to a copy of the state and builds and applies a reverse diff to check equivalence.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/infrastructure-diff.git
cd infrastructure-diff
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`current` and `desired` map resource identifiers to configuration objects.

| Field | Shape in the fixture |
| --- | --- |
| `current` | object (3 keys) |
| `desired` | object (3 keys) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `counts` | Counts of planned changes | `{"create": 1, "delete": 1, "update": 1}` |
| `engineering_analysis.forward_verified` | Applied plan equals desired state | `true` |
| `engineering_analysis.rollback_verified` | Reverse plan recovered original state | `true` |

The `engineering_analysis` section comes from `rollback_plan.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Modify a nested resource, remove one and add another; inspect the forward and rollback plans.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`state_diff.py`](state_diff.py) | Generate infrastructure diff. |
| [`change_plan.py`](change_plan.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`rollback_plan.py`](rollback_plan.py) | Apply and reverse plan in memory. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `rollback_plan.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_rollback_plan.py`](test_rollback_plan.py) pins the following sample expectations (excerpt):

```python
self.assertTrue(report['forward_verified'])
self.assertTrue(report['rollback_verified'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_state_diff.py
python test_change_plan.py
python test_server.py
python test_rollback_plan.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No infrastructure provider is contacted and no real resource is modified. Dependency ordering, migrations and irreversible changes are outside the model.
