---
name: paper-workflow
description: Plan, write, revise or review research manuscripts from traceable evidence. Use for 논문 작성·기획·개정·심사·투고 준비, PaperOrchestra-style writing, or connecting Lean and Rocq proofs, numerical checks and scientific figures to a paper. For figure-only work use paper-figures. Excludes ordinary summaries, slide creation and unrelated code verification.
---

# Research manuscript workflow

Work in the requested language and target venue. Use the applicable stages only. Preserve the scope of outline-only, section-only, review-only or proof-only requests. Read project instructions and the current version before changing anything. Keep prior drafts and receipts intact. For the full method and worked Korean examples read [the writing guide](references/handbook.md).

## Build an argument the reader can check

1. Identify the audience, question, strongest defensible contribution, closest alternative, comparison conditions, main outcome, uncertainty and a result that would narrow the conclusion. Separate planned experiments, observations, simulations, derivations and retrospective analysis. Keep unexecuted work marked NOT_RUN.
2. Map each core claim to a stable ID, supporting file or primary source, exact locator, scope and limitation. Distinguish a source that motivates the problem from one that supports the sentence. Preserve the independent unit, time window, denominators, negative findings and exceptional cases. Check citations against the material actually accessed.
3. Follow [the orchestration guide](references/orchestration.md). When a workspace supplies paper-orchestra-research, read its SKILL.md and integration guide, then use its actual per-project configuration and evidence contract. Else use the portable roles and optional local ledger. Keep these workflows distinct from running Google's upstream code. A local check alone never invokes an external model.
4. After the outline, split source review, mathematical audit, numerical replay and figure planning when they are independent. Supply scoped evidence, hypotheses and expected outputs. Reconcile discrepancies before drafting claims. Require a separate review pass that tries to falsify the strongest inference. Record whether it was independent or a self-check.
5. When a conclusion depends on a mathematical guarantee, or on request, attempt a Lean and Rocq check without waiting for the user to name the tools. Use [the portable checker](references/check-paper.md) in the study directory for registered integer comparisons. For broader theorems follow [the project proof procedure](references/formal.md). Preserve the original statement, domain, quantifiers and assumptions. Check both tool reports and any rejected controls. Report missing tools and unproved steps. Recheck after relevant changes. For observations or estimates, verify the data, uncertainty and inference separately.
6. For manuscript figures follow the companion paper-figures skill and its [context and reuse guide](../paper-figures/references/context.md). When unavailable use the fallback in the writing guide. Match the caption to the actual claim and its limits. Check final size, grayscale, numerical provenance and any panel-specific credit and reuse conditions. Revisit wording and permissions when moving a figure between a paper and a talk.
7. Draft results first. Let each paragraph establish what the next needs. Reuse a derived result with its essential conditions instead of repeating the derivation. Keep the claim map in the study record. Use [the supporting material guide](references/supporting-material.md) to decide what readers need here, where to cite a specific section or table and how to check the separate files. Preserve material counterevidence, uncertainty, citations and required disclosures where readers need them.
8. Read the argument without the working notes. Can the reader reconstruct why the exact conclusion follows? Restore a missing inference. Cut material whose removal leaves meaning, support and scope intact. If only a weaker result follows, name the gap and revise every dependent claim. Check the rendered text, figures and captions.

## Handoff

Report the resulting version and files, supported finding, changes, actual execution and unverified scope. Distinguish document integrity, scientific validity, authorship declarations, release rights and submission authorization. Never invent author details, access links, citations or completed experiments. Keep private project inputs out of shared skills and reusable example bundles. No external submission or upload is implied.

The [synthetic worked example](assets/demo/paper.md) and its proof files are for rehearsal in a disposable copy only. For a new study start with the [working brief](assets/brief.md) or the project's own template. Use the checks appropriate to that project.
