# Install QARL for Codex

Install once per user. QARL bundles [`$qarl`](skills/qarl/SKILL.md), [`$paper-workflow`](skills/paper-workflow/SKILL.md), [`$paper-figures`](skills/paper-figures/SKILL.md) and the [`$qrl` alias](skills/qrl/SKILL.md). The installer needs Python 3.9+ and its standard library. It runs locally. Proof and typesetting tools are optional.

## Agent instructions

1. Reuse the requested checkout of `Infant83/Quantum-Agentic-Research-Lab`. For a first install, clone it into a new directory with an account that has access. Keep the checkout separate from the user's research files.

   ```sh
   gh repo clone Infant83/Quantum-Agentic-Research-Lab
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

For an explicitly requested migration from pristine QRL v1.0.0, use `python3 tools/install.py --migrate-qrl --json`. It backs up the original under `qrl-backup-v1.0.0/qrl` beside the skills directory. Local edits or an existing backup block the migration.
