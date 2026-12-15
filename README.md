# Fission MCP Registry

This repository publishes and tracks the listings of
[Fission](https://github.com/fission-systems/Fission)'s MCP server
(`fission_cli mcp`) in MCP directories and registries. The server itself, and
the `fission-mcp.mcpb` bundle it ships in, are built and released by the
Fission repository; this one only describes them to registries.

## Listings

| Where | Name | How it is kept current |
|---|---|---|
| [Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=fission) | `io.github.fission-systems/fission` | [`publish.yml`](.github/workflows/publish.yml), from this repository |
| [Glama](https://glama.ai/mcp/servers/fission-systems/Fission) | `fission-systems/Fission` | Glama reads [`glama.json`](https://github.com/fission-systems/Fission/blob/main/glama.json) in the Fission repository, so that file stays there |
| Claude Code plugin marketplace | `fission@fission` | [`.claude-plugin/marketplace.json`](https://github.com/fission-systems/Fission/blob/main/.claude-plugin/marketplace.json) in the Fission repository (`/plugin marketplace add fission-systems/Fission`) |

## The official MCP Registry entry

Each Fission release attaches `fission-mcp.mcpb`, an
[MCP bundle](https://github.com/modelcontextprotocol/mcpb) with `fission_cli`
for macOS, Linux x86_64 and Windows x86_64. The registry entry points at that
asset and carries its SHA-256.

[`publish.yml`](.github/workflows/publish.yml) runs when Fission's
[Release downstream](https://github.com/fission-systems/Fission/blob/main/docs/RELEASE_DOWNSTREAM.md)
workflow dispatches it for a new release, every six hours as a catch-up, and
on demand. Fission's shared release check (`release-identity.yml`) resolves
the tag (the latest release by default) and proves it against the release's
`release.json`; a tag that is no longer the latest is skipped. The run stops
if the registry already lists that version. Otherwise it:

1. downloads the release's `fission-mcp.mcpb` and checks it against the
   release's `SHA256SUMS`;
2. renders `server.json` with [`render_server_json.py`](render_server_json.py)
   and checks the digest against the bytes the release URL serves;
3. downloads `mcp-publisher` at a pinned version and verifies its Sigstore
   bundle;
4. logs in with the workflow's GitHub OIDC token and publishes;
5. checks that the registry serves the new version.

No credential is stored. The registry grants the `io.github.fission-systems`
namespace to workflows of repositories that the organization owns, and Fission's
release workflow needs no access to this repository. Pre-releases are never
listed.

To publish or re-check by hand: Actions → *Publish to the MCP Registry* → Run
workflow, with a tag such as `v1.2.0`. Tick *dry run* to download, check,
render and log in without publishing.

## Changing the entry

The name, title, description (100 characters at most) and website are
constants at the top of [`render_server_json.py`](render_server_json.py).
A change takes effect with the next version published; the registry does not
edit versions already listed.

```sh
python3 -m unittest -v
```

## License

Apache-2.0, as Fission.
