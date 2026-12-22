# Install QARL for Codex and Claude

Install once per user. For Claude Code and the Claude app, see [Claude plugin](#claude-plugin). QARL bundles [`$qarl`](skills/qarl/SKILL.md), [`$paper-workflow`](skills/paper-workflow/SKILL.md), [`$paper-figures`](skills/paper-figures/SKILL.md) and the [`$qrl` alias](skills/qrl/SKILL.md). The installer needs Python 3.9+ and its standard library. It runs locally. Proof and typesetting tools are optional.

## Agent instructions

1. Reuse the requested checkout of `Infant83/Quantum-Agentic-Research-Lab`. For a first install, clone the public repository into a new directory. No GitHub login is needed. Keep the checkout separate from research files.

   ```sh
   git clone https://github.com/Infant83/Quantum-Agentic-Research-Lab.git
   cd Quantum-Agentic-Research-Lab
   ```

2. Choose one skills directory. The installer defaults to `$CODEX_HOME/skills` or `~/.codex/skills` when `CODEX_HOME` is unset. For a [Codex user skills directory](https://developers.openai.com/codex/skills/) at `~/.agents/skills`, pass `--dest "$HOME/.agents/skills"` on every invocation. Reuse the existing location. If the bundle is split across locations, report both paths and stop before creating duplicates.

3. From the repository root, run the installer once. It checks all four destinations before writing and reads back the installed files.

   ```sh
   python3 tools/install.py --json
   ```

4. Read the exit code and the single JSON object on stdout. Report `destination` and the per-skill results in `skills`. If `status` is `conflict`, preserve the local files and identify the affected skills. If `status` is `error`, report `error` and any `backup` path. Never delete a conflicting directory to retry.

5. If you can inspect the Codex skill catalog, check for all four names at the reported paths. Otherwise report file verification only. Installation ends here. Leave study files and global instructions unchanged.

## Read-only check

```sh
python3 tools/install.py --check --json
```

| `status` | Exit | Meaning |
| --- | ---: | --- |
| `installed` | 0 | The installer wrote one or more skills and verified all four. |
| `current` | 0 | All four match the checkout. No files changed. |
| `missing` | 1 | The read-only check found missing skills. Run the installer to add them. |
| `conflict` | 1 | An existing skill differs. No files changed. |
| `error` | 1 | An input, filesystem or verification error occurred. Inspect the result before retrying. |

Omit `--json` for plain text. For a trial install, use `--dest` with an empty directory outside Codex's search paths. Use the same destination for the check. When running the [manuscript checker](skills/paper-workflow/references/check-paper.md), set `S` to the reported destination followed by `/paper-workflow`.

## Existing installations

Run the read-only check against the desired checkout. If a skill differs, compare it with a separate trial installation and preserve local changes before upgrading. A normal install never replaces a differing skill.

For a reviewed upgrade, move the previous four skill directories together to a fresh backup outside all discovery paths. Run the installer and its read-only check. Keep the backup until you have reconciled local edits. A new file such as `LICENSE` also makes the file comparison report a conflict.

For an explicitly requested migration from pristine QRL v1.0.0, use `python3 tools/install.py --migrate-qrl --json`. It backs up the original under `qrl-backup-v1.0.0/qrl` beside the skills directory. Local edits or an existing backup block the migration.

## Optional Lean and Rocq checks

Use both provers when the user requests a proof or a conclusion depends on a mathematical guarantee. The agent first identifies the assumptions and statement. The bundled checker runs both tools only for claims marked `"kind": "formal"` in `links.json`. It accepts comparisons of integer sums with `<=`, `<` or `=`. For real analysis or matrix identities, use the study's own Lean and Rocq developments. Reproduce empirical and numerical results separately.

Install Lean 4 and Node.js separately. Set `LEAN_BIN` to the actual Lean executable if needed and `ROCQ_VSIX` to a local copy of [coq-lsp 0.2.4](https://open-vsx.org/api/ejgallego/coq-lsp/0.2.4/file/ejgallego.coq-lsp-0.2.4.vsix). The checker verifies the [pinned digest](docs/REPRODUCE.md) and runs the bundled Rocq 9.1.0 WebAssembly worker through Node. The checker never downloads a prover. The Python installer does not install proof tools.

To try the two modes from a checkout, use fresh output directories.

```sh
python3 -B tools/review.py examples/elephant --verify examples/elephant/claims.json --out .build/links-01
python3 -B tools/review.py examples/elephant-check --out .build/proofs-01
```

The first run should report `LINKS_ONLY`. The second should report `PROVED_FOR_SPEC` for C102 and C103. Inspect `review.json` for each requested ID, both tool statuses and the rejected false control. Missing tools or failed checks leave the proof incomplete. Even a successful proof only covers the stated implications. See the [study workflow](skills/paper-workflow/references/check-paper.md) for the input format and replay command.

## Codex plugin alternative

The root `plugin.json` packages the same four skills using the portable Agent Plugins format. `.codex-plugin/plugin.json` supports Codex clients that use the compatibility format. The repository marketplace points to this checkout; it does not publish the plugin to the public directory. See the [OpenAI packaging guide](https://developers.openai.com/plugins/build/plugins).

Choose either the standalone skill installer above or the plugin. Preserve any existing standalone skills before deciding to switch; plugin installation does not migrate or compare them.

With a Codex CLI that provides `codex plugin add`, run from this checkout:

```sh
codex plugin marketplace add . --json
codex plugin add qarl@qarl-local --json
codex plugin list --marketplace qarl-local --json
```

Check that the list reports `qarl@qarl-local` as installed and enabled. Start a new Codex session in the study folder and verify its skill catalog contains the plugin's `qarl`, `qrl`, `paper-workflow` and `paper-figures` entries. Use the names shown by that client. No MCP server or credentials are bundled; proof and typesetting tools remain optional external dependencies.

The local marketplace uses the checkout's absolute location after registration. Keep the checkout in place. Codex loads a cached copy, so source edits alone do not establish that an installed plugin is current. Follow the client's refresh workflow and inspect the resulting cache before reporting an update. The Python installer's `--check` compares standalone skills only.

For a disposable CLI rehearsal, set `CODEX_HOME` to a new temporary directory for all three commands. This leaves the user's normal plugin configuration unchanged. Verify the four cached skill directories against `skills/` as well as the CLI's enabled state. Desktop plugin discovery and scientific validation require their own checks.

## Claude plugin

`.claude-plugin/` lists the same four skills as a Claude plugin marketplace named `qarl-lab`, with the repository root as the plugin. `skills/` stays the single source. The Claude manifest has no `version`, so installs from the repository follow each commit. No MCP server, hooks or credentials are bundled.

Choose one source per Claude Code installation to avoid duplicates. To [install from GitHub](https://code.claude.com/docs/en/plugins/install) in one step, run `/plugin install qarl --marketplace Infant83/Quantum-Agentic-Research-Lab` in Claude Code. The local checkout and account options below are alternatives.

### Claude Code on this machine

Register the checkout as a local marketplace. Claude Code reads a local marketplace in place, so a `git pull` in the checkout takes effect at the next session or after `/reload-plugins`. Keep the checkout in place; moving it breaks the registration.

```sh
claude plugin marketplace add /absolute/path/to/Quantum-Agentic-Research-Lab
claude plugin install qarl@qarl-lab
claude plugin details qarl
```

Check that the details list `paper-figures`, `paper-workflow`, `qarl` and `qrl`. Claude prefixes plugin skills with the plugin name, for example `/qarl:qarl`, and also selects them from the request. Run `claude plugin validate .` from the checkout after editing either manifest.

### Claude account

After the commit reaches the default branch on GitHub, add `Infant83/Quantum-Agentic-Research-Lab` with **Add marketplace** on the Claude Plugins page and install `qarl`. If the repository is private, the account needs GitHub access to it. Select **Update** on the marketplace to receive later pushes.

On a Team or Enterprise plan, an Owner can instead sync the repository from Organization settings > Plugins & skills, which can resync on each push to the default branch. Sharing QARL with an organization is a separate decision for the owner.
