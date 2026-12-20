# Quantum Agentic Research Lab (QARL)

**English** · [한국어](README.ko.md)

QARL is a set of Codex skills for designing studies, checking scientific claims, writing papers and preparing research talks. The word *Agentic* describes how AI agents share the work of reviewing sources, checking calculations, and preparing figures.

## Why “Quantum”?

QARL takes its name from three research interests.

- **Quantum materials** — how quantum effects give materials their electronic, magnetic, and transport properties
- **Quantum computing** — quantum algorithms, circuits, and comparisons with classical methods
- **Quantum chemistry and electronic structure** — quantum-mechanical calculations for molecules and solids, including density functional theory (DFT)

You can use QARL in any field. Whether you’re comparing machine learning models or analyzing a survey, pick a claim in your paper and ask, **“Which result supports this sentence, and what would change the conclusion?”**

[Read the example paper](examples/elephant/elephant.pdf) · [Install QARL](#install-qarl) · [Try a research task](#try-a-research-task) · [Reproduce the example](#reproduce-the-example)

## Can an elephant fit in a refrigerator and still turn around?

Open the refrigerator. Put the elephant inside. Close the door.

Our [two-page paper](examples/elephant/elephant.pdf) takes a closer look at **step two**.

[![Two square refrigerators of the same size. In the first, all eleven sample points fit but the trunk sticks out. In the second, a 6.521-degree tilt brings the entire outline inside.](examples/elephant/fridges.png)](examples/elephant/elephant.pdf)

We draw the elephant with a short Fourier series. Eleven samples at equal intervals of the curve parameter are enough to reconstruct the entire outline. All eleven points fit inside a square of side 150. **Between two of them, the tip of the trunk sticks out.**

The [calculation](examples/elephant/clearance.py) treats the elephant as a rigid cutout in a square. All lengths use the drawing's scale.

| Test | Minimum side length (approx.) | Fits at 150? |
|---|---:|:---:|
| Check only the eleven points | 147.22 | Yes |
| Check the full upright outline | 154.52 | No |
| Tilt the elephant by 6.521° | 146.43 | Yes |
| Let it turn around inside | 171.69 | No |

The elephant fits facing either way, but it cannot turn from one pose to the other. So ask which way it wants to face **before** putting it in.

This teaching example uses the two-column layout of *Physical Review Letters*. To check the last row, follow `C006` in the [claim map](examples/elephant/links.json) to the longest chord calculation and its [numerical bounds](examples/elephant/results.txt). The [rotation plot](examples/elephant/turn.pdf) shows where the elephant gets stuck.

[LaTeX manuscript](examples/elephant/elephant.tex) · [References](examples/elephant/references.bib) · [Figure code](examples/elephant/figures.py) · [Korean walkthrough](examples/elephant/README.md)

## Install QARL

You need Python 3.9 or later and a Codex environment to use the skills. The installer uses only the Python standard library. To clone with the GitHub CLI, sign in with an account that has access to this repository.

```sh
gh repo clone Infant83/Quantum-Agentic-Research-Lab
cd Quantum-Agentic-Research-Lab
python3 tools/install.py
python3 tools/install.py --check
```

The installer writes to `$CODEX_HOME/skills` or, by default, `~/.codex/skills`. It leaves matching files alone and stops before writing if an existing skill differs. Add `--dest PATH` to both installer commands to try a separate directory. The `--check` flag is read-only.

<details>
<summary>Upgrading from QRL v1.0.0</summary>

Run `python3 tools/install.py --migrate-qrl` from the new checkout. The installer backs up an unmodified QRL v1.0.0 installation before replacing it with the compatibility alias. The default backup path is `~/.codex/qrl-backup-v1.0.0/qrl`. If you edited the old skill, the installer preserves your changes and stops.

</details>

## Try a research task

Open your study folder in Codex and start a new conversation. Give QARL a concrete question, the evidence you have, and the output you want.

> `$qarl` Prepare a 15-minute conference talk from the paper in this folder. Reserve three minutes for questions. Include speaker notes and mark the sources of the figures.

> `$qarl` Review this draft without editing it. Run the registered integer claims through Lean and Rocq and tell me which conclusions still depend on numerical evidence.

The installed [talk guide](skills/qarl/references/research-talks.md) and [manuscript checker](skills/paper-workflow/references/check-paper.md) work in existing projects. You can also run the checker from the study directory. Replace `manuscripts/v1` with the folder containing your `links.json`. Choose a new run directory each time.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/paper-workflow"
python3 -B "$S/scripts/check_paper.py" manuscripts/v1 --out runs/check-01
```

> `$qarl` A coupling in my three-site quantum network has weakened. Should I restore that link or spend the same coupling budget on a bypass? Design the smallest test that could distinguish the strategies. Draw the setup and write a caption. I have no simulation results yet.

The [study plan](examples/three-site/protocol.md) and [diagram](examples/three-site/fig1.pdf) show what you can prepare before running a simulation. The study is marked `NOT_RUN`. The plan, [TikZ diagram](skills/qarl/assets/network-ko.tex), and [rebuild instructions](examples/three-site/README.md) are in Korean.

| Skill | Example prompt |
|---|---|
| [`$qarl`](skills/qarl/SKILL.md) | Find the strongest claim in my abstract. Trace it to the underlying data and report any gap without editing the manuscript. |
| [`$paper-workflow`](skills/paper-workflow/SKILL.md) | Compare the assumptions in Theorem 2 with the numerical experiment. Identify a counterexample or explain what remains unchecked. |
| [`$paper-figures`](skills/paper-figures/SKILL.md) | Rebuild Figure 2 from the CSV, verify the units and denominators, and check the grayscale proof at column width. |

The original [`$qrl`](skills/qrl/SKILL.md) skill name remains an alias for `$qarl`.

For larger projects, QARL can divide source review, numerical checks, and figure design among agents. It distinguishes independent review from self-checks and asks reviewers to reconcile conflicting evidence before revising the text.

Keep data and unpublished manuscripts in the relevant study folder. Keep credentials out of the repository.

## Turn the paper into a talk

For a conference, ask whether an elephant that fits facing either way can turn around inside. In a seminar, ask why eleven samples can determine the curve yet miss the tip of the trunk. In a workshop, let participants choose a refrigerator size and test their predictions. The [talk guide in Korean](docs/research-talks-ko.md) includes speaker notes, a planning sheet, and review questions for seven settings.

## Check a manuscript claim

The [short companion note](examples/elephant-check/paper.md) takes the numerical bounds from the paper as inputs. Can you reserve 1.78 units on each side? What if the cabinet grows to 160 units? The [claim ledger](examples/elephant-check/links.json) connects each sentence to evidence and states two integer implications.

```sh
python3 -B tools/review.py examples/elephant --verify examples/elephant/claims.json --out .build/paper-01
python3 -B tools/review.py examples/elephant-check --out .build/check-01
python3 -B tools/review.py .build/check-01/packet --verify .build/check-01/claims.json --out .build/check-02
```

The first command checks local evidence and file hashes (`LINKS_ONLY`). The next two require a [local Lean executable, Node.js and a pinned Rocq WebAssembly bundle](docs/REPRODUCE.md). Export `LEAN_BIN` and `ROCQ_VSIX` or pass `--lean` and `--rocq-vsix`. Each run needs a fresh output folder. The checkout and installed skill share the same checker.

Read `review.md` for the scope of each claim and `review.json` for the diagnostics and versions. `PROVED_FOR_SPEC` covers the generated integer statements and their concrete witnesses. Each prover must also reject a deliberately false comparison. Reviewers still need to check the geometry, numerical error, evidence and translation from prose. The [verification guide in Korean](docs/paper-verification-ko.md) walks through a counterexample and a replay.

## Reproduce the example

Run these commands from the repository root. You can check the examples without installing the Codex skills.

```sh
python3 -m unittest discover -s tests -v
python3 skills/paper-workflow/scripts/packet.py examples/elephant --verify examples/elephant/claims.json
```

The second command checks the local references and file hashes for all six claims. Assessing whether the evidence supports the conclusion requires a separate scientific review.

To recalculate the clearances, install NumPy in your Python environment. To rebuild the figures and paper as well, add Matplotlib 3.7 or later and a TeX distribution with pdfLaTeX, BibTeX, REVTeX 4.2, the `apsrev4-2` bibliography style, and the [packages used by the manuscript](examples/elephant/elephant.tex), including `capt-of`.

```sh
python3 examples/elephant/clearance.py --check
python3 examples/elephant/reproduce.py --out .build/elephant-01
```

Open `.build/elephant-01/elephant.pdf` to inspect the result. Choose a fresh output directory for each run. The script compares the rebuilt PDFs with the originals. Fonts and tool versions can affect the file hashes.

## More examples and guides

- **Mathematics and typesetting** — The [one-page note](examples/article.pdf) asks how many of ten cases must pass both tests if at least nine pass A and at least eight pass B. The [Lean and Rocq report](examples/example-proof.json) covers four arithmetic statements in this example. To rebuild the note and its color and grayscale proofs, run `python3 tools/rehearse.py --out .build/note-01` with Matplotlib, pdfLaTeX, and Poppler installed.
- **Research workflow** — The division of roles draws on [PaperOrchestra](https://github.com/google-research/paper-orchestra). The installer and example scripts run locally without calling Google's program or an external model API.
- **Korean documentation** — [Nine-page guide](docs/QARL-guide-ko.pdf) · [Research standard](skills/qarl/references/standard.md) · [Study template](skills/qarl/assets/protocol.md) · [Reproduction guide](docs/REPRODUCE.md)
