"""Modo write del latido: con main local divergido se lee origin/main."""
import os
import subprocess
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "secretary/routines/ops/sec-heartbeat-state.sh"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def commit(repo, name, text):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    git(repo, "add", name)
    git(repo, "commit", "-q", "-m", name)


def clone(tmp_path, origin, name):
    repo = tmp_path / name
    git(tmp_path, "clone", "-q", str(origin), str(repo))
    git(repo, "config", "user.email", "t@t")
    git(repo, "config", "user.name", "t")
    return repo


def test_write_con_main_divergido_lee_origin(tmp_path):
    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    inst = clone(tmp_path, origin, "inst")
    commit(inst, ".secretary.yml", "paths:\n  extractors:\n    meetings:\n      memory: extractors/meetings/memory\n")
    git(inst, "push", "-q", "origin", "HEAD:main")

    other = clone(tmp_path, origin, "other")
    commit(other, "extractors/meetings/memory/acciones.md",
           f"## acc-20260101-001\n\n- descripcion: solo en origin\n- dueño: mía\n"
           f"- deadline: {date.today().isoformat()}\n- estado: abierta\n")
    git(other, "push", "-q", "origin", "main")
    commit(inst, "local.txt", "commit sin push\n")

    env = {**os.environ, "SECRETARY_INSTANCE": str(inst), "XDG_STATE_HOME": str(tmp_path / "state"),
           "SECRETARY_COWORK_ROOT": str(tmp_path / "cowork"), "HEARTBEAT_STATUS_CMD": "true"}
    r = subprocess.run(["bash", str(SCRIPT)], env=env, capture_output=True, text=True)

    assert r.returncode == 0, r.stderr
    latest = (inst / "subsystem/heartbeat/latest.md").read_text(encoding="utf-8")
    assert "acc-20260101-001" in latest
    assert len(git(inst, "worktree", "list").splitlines()) == 1
