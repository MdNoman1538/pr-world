"""Vercel entrypoint: PR World v5 in view mode (the finished 12-PR run, Menu -> View as, no sign-in).

Vercel finds this file by its name (app.py at the project root) and serves the ASGI object `app`.

Why a separate entrypoint: on Vercel the project files are read-only and only /tmp can be written.
The server writes a SQLite database (people, sign-offs, feedback, audit log), a secrets file and,
from the admin page, the team settings. This file builds a config from access.example.yaml with
absolute paths into the read-only project and points everything the server writes at /tmp.

Limits, by design of the platform: /tmp is per instance and is wiped when an instance stops, so
sign-offs and admin changes do not persist. Every cold start reseeds the demo people from the config.
Set PRW_SESSION_SECRET and PRW_SIGNING_SECRET in the Vercel project; otherwise each instance
makes its own secrets and a session started on one instance is not valid on another.
"""

import os
import shutil
import sys

import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(ROOT, "world-v5")
SERVER = os.path.join(WORLD, "server")
REVIEWER = os.path.join(ROOT, "ai-reviewer", "backend")
STATE = os.environ.get("PRW_STATE_DIR", "/tmp/prw")  # the only writable place on Vercel

sys.path.insert(0, SERVER)
from prw_server.app import build_app  # noqa: E402


def write_config() -> str:
    os.makedirs(STATE, exist_ok=True)
    with open(os.path.join(SERVER, "access.example.yaml"), encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh) or {}

    settings_src = os.path.join(REVIEWER, "prworld.yaml")
    settings = None
    if os.path.exists(settings_src):  # a writable copy, so saving from the admin page works
        settings = os.path.join(STATE, "prworld.yaml")
        if not os.path.exists(settings):
            shutil.copyfile(settings_src, settings)

    cfg.update(
        data=os.path.join(WORLD, "viewer", "data"),
        viewer=os.path.join(WORLD, "viewer2", "dist"),
        reviewer=REVIEWER,
        settings=settings,
        database=os.path.join(STATE, "prw-server.db"),
        secrets_file=os.path.join(STATE, ".prw-secrets.json"),
        cookie_secure=True,  # Vercel always serves https
    )
    path = os.path.join(STATE, "access.yaml")  # the server writes its check file next to it
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(cfg, fh, sort_keys=False)
    return path


app = build_app(write_config())
