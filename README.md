# Quantum Agentic Research Lab (QARL)

[한국어](README.ko.md) · [Installation guide](INSTALL.md) · [Research workflow](skills/qarl/SKILL.md)

QARL is a set of Codex skills for planning studies, reviewing literature and turning results into papers, technical reports, figures and talks. Agents can divide the work and trace each claim back to its evidence.

*Quantum* reflects our interests in quantum materials, quantum computing, density functional theory (DFT) and quantum chemistry. You can use QARL in any field.

## Install

Give Codex this prompt to install QARL once across projects.

> Install QARL from https://github.com/Infant83/Quantum-Agentic-Research-Lab using INSTALL.md. Verify all four skills and report any conflicts without overwriting local changes.

For a manual install, use Python 3.9+ and sign in to the GitHub CLI with an account that has repository access.

```sh
gh repo clone Infant83/Quantum-Agentic-Research-Lab
cd Quantum-Agentic-Research-Lab
python3 tools/install.py --json
```

The installer verifies the files it writes. Run `python3 tools/install.py --check --json` for a read-only check.

Prefer a plugin? The checkout also bundles all four skills as a [local Codex plugin](INSTALL.md#codex-plugin-alternative) and a [Claude plugin](INSTALL.md#claude-plugin). Choose one installation method to avoid duplicate skill entries.

## Use QARL

Open your study folder in Codex and try one of these prompts.

| Task | Prompt |
| --- | --- |
| Plan a study | `$qarl` Design the smallest experiment that could rule out this hypothesis. |
| Review a paper | `$qarl` Trace the main claim in my abstract to the data. Report gaps without editing the draft. |
| Prepare a seminar | `$qarl` Turn this paper into a 15-minute talk. Explain why we chose this method and where it fails. Include speaker notes. |

## Examples

- [Plan a quantum network experiment](examples/three-site/protocol.md) before collecting data.
- Reproduce the [calculation](examples/elephant/clearance.py) behind a two-page paper on [fitting an elephant into a refrigerator](examples/elephant/elephant.pdf).
- [Check a mathematical argument](examples/article.pdf) against a [Lean and Rocq proof record](examples/example-proof.json).

[Study template](skills/qarl/assets/protocol.md) · [Manuscript checks](skills/paper-workflow/references/check-paper.md) · [Figures](skills/paper-figures/SKILL.md) · [Talks](skills/qarl/references/research-talks.md) · [Reproduction guide (Korean)](docs/REPRODUCE.md)
