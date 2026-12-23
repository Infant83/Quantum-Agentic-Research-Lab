# Quantum Agentic Research Lab (QARL)

[한국어](README.ko.md) · [Installation guide](INSTALL.md) · [Research workflow](skills/qarl/SKILL.md)

QARL helps Codex and Claude agents plan studies, review literature and turn results into papers, technical reports, figures and talks. Agents can divide the work and trace each claim back to its evidence.

*Quantum* reflects our interests in quantum materials, quantum computing, density functional theory (DFT) and quantum chemistry. You can use QARL in any field.

## Install

Give Codex this prompt to install QARL once across projects.

> Install QARL from https://github.com/Infant83/Quantum-Agentic-Research-Lab using INSTALL.md. Verify all four skills and report any conflicts without overwriting local changes.

For standalone Codex skills, use Git and Python 3.9+. The public checkout needs no GitHub login.

```sh
git clone https://github.com/Infant83/Quantum-Agentic-Research-Lab.git
cd Quantum-Agentic-Research-Lab
python3 tools/install.py --json
```

The installer verifies the files it writes. Run `python3 tools/install.py --check --json` for a read-only check.

Prefer a plugin? Choose one installation method per client. See the [Codex plugin](INSTALL.md#codex-plugin-alternative) and [Claude plugin](INSTALL.md#claude-plugin) guides. In Claude Code you can install directly with this command.

```text
/plugin install qarl --marketplace Infant83/Quantum-Agentic-Research-Lab
```

## Use QARL

Open your study folder. Use `$qarl` in Codex or `/qarl:qarl` with the Claude Code plugin.

| Task | Prompt |
| --- | --- |
| Plan a study | `$qarl` Design the smallest experiment that could rule out this hypothesis. |
| Review a paper | `$qarl` Trace the main claim in my abstract to the data. Report gaps without editing the draft. |
| Check a bound | `$qarl` Check the central inequality with Lean and Rocq. State the assumptions and what the proof leaves open. |
| Prepare a seminar | `$qarl` Turn this paper into a 15-minute talk. Explain why we chose this method and where it fails. Include speaker notes. |

## Examples

- [Plan a quantum network experiment](examples/three-site/protocol.md) before collecting data.
- Reproduce the [calculation](examples/elephant/clearance.py) behind a two-page paper on [fitting an elephant into a refrigerator](examples/elephant/elephant.pdf).
- [Check a mathematical argument](examples/article.pdf) against a [Lean and Rocq proof record](examples/example-proof.json).

[Study template](skills/qarl/assets/protocol.md) · [Manuscript checks](skills/paper-workflow/references/check-paper.md) · [Supporting material](skills/paper-workflow/references/supporting-material.md) · [Figures](skills/paper-figures/SKILL.md) · [Talks](skills/qarl/references/research-talks.md) · [Reproduction guide (Korean)](docs/REPRODUCE.md)

[Optional Lean and Rocq checks](INSTALL.md#optional-lean-and-rocq-checks) · [MIT for software and skills](LICENSE) · [Scope and exclusions](LICENSING.md)
