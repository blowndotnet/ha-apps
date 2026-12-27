#!/usr/bin/env python3
"""Writes an app's folder from the newest version published by its repository.

Usage: update_app.py <folder>

Does nothing when there is no published version yet. Fails when the version's
image can't be pulled without signing in, as Home Assistant couldn't either.
"""

import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

import jinja2
from jinja2.sandbox import ImmutableSandboxedEnvironment

REPOSITORY = "blowndotnet/app-code-server"
REPOSITORY_URL = f"https://github.com/{REPOSITORY}"
IMAGE = "blowndotnet/code-server"
SOURCE = "code-server"
PLATFORMS = {"linux/amd64", "linux/arm64"}
CHANNELS = {"code-server": "stable", "code-server-edge": "edge"}

ROOT = Path(__file__).resolve().parent.parent


def fetch(url, headers=None):
    """Returns the response body, or None when the server answers 404."""
    request = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return None
        raise


def github(path):
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.environ.get("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    body = fetch(f"https://api.github.com/repos/{REPOSITORY}/{path}", headers)
    return None if body is None else json.loads(body)


def newest(channel):
    """Returns the newest version as (version, git ref, changelog), or None."""
    if channel == "edge":
        sha = github("commits/main")["sha"]
        changelog = (
            f"Built from commit [{sha[:7]}]({REPOSITORY_URL}/commit/{sha}).\n\n"
            f"[All recent changes]({REPOSITORY_URL}/commits/main)\n"
        )
        return sha[:7], sha, changelog
    release = github("releases/latest")
    if release is None:
        return None
    tag = release["tag_name"]
    return tag.removeprefix("v"), tag, link_pull_requests(release["body"] or "")


def link_pull_requests(notes):
    """Home Assistant doesn't turn references such as (#12) into links."""
    notes = notes.replace("\r\n", "\n").strip()
    linked = re.sub(r"\(#(\d+)\)", rf"([#\1]({REPOSITORY_URL}/pull/\1))", notes)
    return f"{linked}\n"


def image_exists(version):
    """Checks that the image can be pulled by anyone, on every platform."""
    try:
        body = fetch(f"https://ghcr.io/token?scope=repository:{IMAGE}:pull")
        token = json.loads(body)["token"]
        manifest = fetch(
            f"https://ghcr.io/v2/{IMAGE}/manifests/{version}",
            {
                "Accept": "application/vnd.oci.image.index.v1+json",
                "Authorization": f"Bearer {token}",
            },
        )
    except urllib.error.HTTPError as err:
        if err.code in (401, 403):
            sys.exit(f"::error::ghcr.io/{IMAGE} is not a public package")
        raise
    if manifest is None:
        return False
    found = {
        f"{entry['platform']['os']}/{entry['platform']['architecture']}"
        for entry in json.loads(manifest).get("manifests", [])
    }
    if missing := PLATFORMS - found:
        sys.exit(f"::error::{IMAGE}:{version} lacks {', '.join(sorted(missing))}")
    return True


def app_config(config, channel, version):
    """Points the app's own config.yaml at the published image."""

    def replace(key, value):
        nonlocal config
        config, count = re.subn(
            rf"^{key}: .*$", lambda _: f"{key}: {value}", config, flags=re.M
        )
        if count != 1:
            sys.exit(f"::error::Expected one '{key}' in config.yaml, got {count}")

    # Quoted, as YAML reads a commit such as 1234567 or 12e4567 as a number
    replace("version", f'"{version}"\nimage: ghcr.io/{IMAGE}')
    if channel == "edge":
        replace("name", "Coder VS code-server (edge)")
        replace("slug", "code-server-edge\nstage: experimental")
    return config


def render_readme(template, channel, version):
    # The template comes from another repository, so it must not be able to run
    # code here, where the workflow has a token with write access
    environment = ImmutableSandboxedEnvironment(
        keep_trailing_newline=True,
        trim_blocks=True,
        undefined=jinja2.StrictUndefined,
    )
    return environment.from_string(template).render(
        channel=channel, repo=REPOSITORY_URL, version=version
    )


def main(folder):
    channel = CHANNELS[folder]
    if (found := newest(channel)) is None:
        print(f"{folder}: nothing released yet")
        return
    version, ref, changelog = found
    if not image_exists(version):
        print(f"{folder}: the image for {version} is not published yet")
        return

    # Read everything first, so that a failure leaves the folder as it was
    raw = f"https://raw.githubusercontent.com/{REPOSITORY}/{ref}/{SOURCE}"
    files = {}
    for name in ("config.yaml", ".README.j2", "DOCS.md", "icon.png", "logo.png"):
        files[name] = fetch(f"{raw}/{name}")
        if files[name] is None:
            sys.exit(f"::error::{SOURCE}/{name} doesn't exist at {ref}")
    config = app_config(files["config.yaml"].decode(), channel, version)
    readme = render_readme(files.pop(".README.j2").decode(), channel, version)
    files["config.yaml"] = config.encode()
    files["README.md"] = readme.encode()
    files["CHANGELOG.md"] = changelog.encode()

    target = ROOT / folder
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir()
    for name, content in files.items():
        (target / name).write_bytes(content)

    print(f"{folder}: {version}")
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as file:
            file.write(f"version={version}\n")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in CHANNELS:
        sys.exit(f"Usage: update_app.py <{'|'.join(CHANNELS)}>")
    main(sys.argv[1])
