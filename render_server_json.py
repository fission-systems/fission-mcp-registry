#!/usr/bin/env python3
"""Render the official MCP Registry entry for one Fission release.

    render_server_json.py <tag> <fission-mcp.mcpb> [--repo owner/name]

Prints the `server.json` that `mcp-publisher publish` sends to
registry.modelcontextprotocol.io. The entry points at the `fission-mcp.mcpb`
asset attached to the Fission release <tag> and carries that file's SHA-256,
so a client can check the bundle it downloads. Only final release tags
(vX.Y.Z) are accepted: the registry keeps every version it is given, and a
pre-release should not be listed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SERVER_NAME = "io.github.fission-systems/fission"
ASSET = "fission-mcp.mcpb"
SCHEMA = "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json"
# The registry caps `description` at 100 characters.
DESCRIPTION = "Binary analysis for ELF, PE and Mach-O: disassemble, decompile to C, emulate, and verify by running."
WEBSITE = "https://fission-systems.dev"
TAG_RE = re.compile(r"^v(\d+\.\d+\.\d+)$")


def version_of(tag: str) -> str:
    match = TAG_RE.match(tag)
    if not match:
        raise SystemExit(f"not a final release tag: {tag!r} (expected vX.Y.Z)")
    return match.group(1)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def server_json(tag: str, bundle: Path, repo: str) -> dict:
    version = version_of(tag)
    return {
        "$schema": SCHEMA,
        "name": SERVER_NAME,
        "title": "Fission",
        "description": DESCRIPTION,
        "repository": {"url": f"https://github.com/{repo}", "source": "github"},
        "websiteUrl": WEBSITE,
        "version": version,
        "packages": [{
            "registryType": "mcpb",
            "identifier": f"https://github.com/{repo}/releases/download/{tag}/{ASSET}",
            "version": version,
            "fileSha256": sha256(bundle),
            "transport": {"type": "stdio"},
        }],
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tag")
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--repo", default="fission-systems/Fission")
    args = parser.parse_args(argv)
    if args.bundle.name != ASSET:
        raise SystemExit(f"bundle must be named {ASSET}")
    print(json.dumps(server_json(args.tag, args.bundle, args.repo), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
