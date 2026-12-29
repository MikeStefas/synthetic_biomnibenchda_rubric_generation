"""Lite Docker runner for invoking `agy` CLI inside an isolated, auto-cleaned container."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import docker

DEFAULT_IMAGE = "python:3.11-slim"
DEFAULT_AGY_BIN = Path(shutil.which("agy") or Path.home() / ".local" / "bin" / "agy")
DEFAULT_AUTH_DIR = Path("experiment2/.agy-docker-auth")

_CONTAINER_SCRIPT = """
set -e
mkdir -p "$HOME"
if [ -d /agy-auth ] && [ "$(ls -A /agy-auth 2>/dev/null)" ]; then
  cp -a /agy-auth/. "$HOME"/
fi
EFFORT_ARGS=""
if [ -n "$AGY_EFFORT" ]; then
  EFFORT_ARGS="--effort $AGY_EFFORT"
fi
exec /usr/local/bin/agy --no-server \
  --model "$AGY_MODEL" \
  $EFFORT_ARGS \
  --dangerously-skip-permissions \
  --print-timeout "$AGY_TIMEOUT" \
  -p "$(cat /work/.prompt.txt)"
""".strip()


def get_docker_client() -> docker.DockerClient:
    """Connect to the local Docker daemon (falls back cleanly to `/var/run/docker.sock`)."""
    if not os.environ.get("DOCKER_HOST") and Path("/var/run/docker.sock").exists():
        return docker.DockerClient(base_url="unix:///var/run/docker.sock")
    return docker.from_env()


def login_docker_auth(
    auth_dir: Path = DEFAULT_AUTH_DIR,
    image: str = DEFAULT_IMAGE,
    agy_bin: Path = DEFAULT_AGY_BIN,
) -> None:
    """One-time interactive `agy login --no-browser` saved into `auth_dir` for container runs."""
    auth_dir = Path(auth_dir)
    auth_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    if not env.get("DOCKER_HOST") and Path("/var/run/docker.sock").exists():
        env["DOCKER_HOST"] = "unix:///var/run/docker.sock"

    cmd = [
        "docker", "run", "-it", "--rm",
        "--user", f"{os.getuid()}:{os.getgid()}",
        "-e", "HOME=/auth",
        "-v", f"{agy_bin.resolve()}:/usr/local/bin/agy:ro",
        "-v", f"{auth_dir.resolve()}:/auth:rw",
        image,
        "/usr/local/bin/agy", "login", "--no-browser",
    ]
    subprocess.run(cmd, env=env, check=True)


def run_agy_in_docker(
    stage_dir: Path | str,
    prompt: str,
    out_path: Path | str,
    model: str = "gemini-helium-medium",
    effort: str | None = None,
    timeout_sec: int = 300,
    image: str = DEFAULT_IMAGE,
    agy_bin: Path = DEFAULT_AGY_BIN,
    auth_dir: Path = DEFAULT_AUTH_DIR,
    mem_limit: str = "1500m",
    client: docker.DockerClient | None = None,
) -> Path:
    """Run `agy` inside a throwaway container mounted ONLY to `stage_dir`, save `rubric.txt`, and always remove container."""
    stage = Path(stage_dir).resolve()
    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    prompt_file = stage / ".prompt.txt"
    prompt_file.write_text(prompt, encoding="utf-8")

    volumes = {
        str(stage): {"bind": "/work", "mode": "rw"},
        str(Path(agy_bin).resolve()): {"bind": "/usr/local/bin/agy", "mode": "ro"},
    }
    auth_path = Path(auth_dir).resolve()
    if auth_path.is_dir():
        volumes[str(auth_path)] = {"bind": "/agy-auth", "mode": "ro"}

    env = {
        "HOME": "/tmp/agy_home",
        "AGY_MODEL": model,
        "AGY_EFFORT": effort or "",
        "AGY_TIMEOUT": f"{timeout_sec}s",
    }

    docker_client = client or get_docker_client()
    container = docker_client.containers.create(
        image=image,
        command=["sh", "-c", _CONTAINER_SCRIPT],
        working_dir="/work",
        user=f"{os.getuid()}:{os.getgid()}",
        environment=env,
        volumes=volumes,
        mem_limit=mem_limit,
    )

    try:
        container.start()
        res = container.wait(timeout=timeout_sec + 30)
        stdout = container.logs(stdout=True, stderr=False).decode("utf-8", errors="replace").strip()
        stderr = container.logs(stdout=False, stderr=True).decode("utf-8", errors="replace").strip()
        if res["StatusCode"] != 0:
            raise RuntimeError(f"agy container failed (rc={res['StatusCode']}):\n{stderr[-1500:] or stdout[-1500:]}")
    finally:
        container.remove(force=True)
        prompt_file.unlink(missing_ok=True)

    staged_rubric = stage / "rubric.txt"
    content = staged_rubric.read_text(encoding="utf-8").strip() if staged_rubric.is_file() else stdout
    if not content:
        raise RuntimeError("agy container exited 0 but produced no rubric.txt or stdout.")

    out_file.write_text(content + "\n", encoding="utf-8")
    return out_file
