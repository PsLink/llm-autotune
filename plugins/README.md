# Plugins

Plugins add features to LLM AutoTune without changing the platform. Each is a
Python package (and optionally pages for the web UI) installed into the
backend image, found through the `llm_autotune.plugins` entry point and
switched on by `AUTOTUNE_PLUGINS` (comma-separated). A plugin imports from the
platform only through `app.plugin_api`; `scripts/check_plugin_boundaries.py`
and each plugin's lint settings keep it that way.

| Plugin | What it adds |
| --- | --- |
| `hub` | The Baseline Hub: tracks (a model on a card type, measured by a locked benchmark), entries measured by jobs, boards, recipe rules, contest forwarding. Its API is `/api/v1/hub` (the older `/api/baseline-hub` is deprecated). `hub/frontend` holds its pages; `hub/agent_skills` a performance-report skill. |
| `pricing` | Model prices and the revenue board. Requires `hub`. |
| `autoreport` | LLM-written reports of a track's results. |
| `testing` | Test helpers the plugins' tests share; never installed in an image. |

## Hub weights checks on Kubernetes

The Hub uses the first listed image to check a track's weights. With no
listed image, the API and worker use `docker.io/library/busybox:1.37.0`.
For private registries, set `AUTOTUNE_HUB_WEIGHTS_PROBE_IMAGE` in both
process environments to an image the nodes can pull that provides `sh`
and `test`. This fallback also applies to the creation form and track
preflight. Entry preflight and execution use the submitted image.

## Tests

```bash
cd backend && uv sync --extra dev && cd ..
uv pip install --python backend/.venv/bin/python --no-deps \
  -e plugins/testing -e plugins/hub/backend -e plugins/pricing/backend -e plugins/autoreport/backend
cd plugins/hub/backend
PYTHONPATH=../../../backend ../../../backend/.venv/bin/python -m pytest -q
```

Each plugin's suite enables only that plugin and what it requires;
`AUTOTUNE_PLUGINS=hub,pricing,autoreport` runs them all together, as CI does
(`.github/workflows/plugins.yml`).
