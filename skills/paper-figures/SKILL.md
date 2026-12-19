---
name: paper-figures
description: Create, revise or audit journal and conference paper figures, scientific plots, methods diagrams and their captions from research data or models. Use for 논문 그림·도판·피규어, 학술 그래프, 인쇄용 그림 검수, Matplotlib or TikZ manuscript figures, including the figure stage when drafting a paper. Ordinary slides, dashboards, illustrations and unrelated data analysis are outside this scope.
---

# Paper figures

Use the user's requested language, data, target venue and tools. For this user's manuscripts, favor the visual grammar of a research paper. Make the physical system, measurement, comparison and uncertainty easy to inspect. The recipe is portable across disciplines.

## Choose the figure before choosing a palette

- Identify the reader's question, the supporting equation or data source, the independent unit and the claim the panel can support. For revisions inspect the existing source, caption, rendered plate and manuscript placement before deciding what to keep. For a review-only request give a critique and preserve the files.
- Prefer Matplotlib for measured and simulated results and LaTeX/TikZ for mechanisms, topology, geometry and aligned drive traces. Respect an existing scientific toolchain when it serves the evidence. Draw scientific marks directly from values. Avoid HTML cards, presentation-style headlines, ornamental flows and AI-generated approximations to data.
- Keep variables, units, typography and the meaning of repeated encodings stable. Change the kind of plot, annotation and amount of color with the question. Do not impose a branded palette or rotate colors merely to create variety. A monochrome mechanism, hatched comparison, sparse colored data plot and annotated count matrix can coexist. Let captions do the prose work.
- [Figure choices and checks](references/choices.md) gives worked decisions for topology, distributions, repeated observations, conditional counts and crowded marks. Consult the relevant parts when choosing or auditing a panel.

## Preserve meaning

- Trace quantities to the active project's inputs. Check row and group counts, denominators, units, time order, joins, missing values, sign conventions and thresholds. Distinguish measurement, exact-model evaluation, fit, theoretical bound and illustration. Keep independent cases separate from nested repeats. Never use example values in the user's results.
- Compare recomputed plot values to the reported statistics. Replay uncertainty with the original independent unit, pairing, estimator, order, seed and draws when available. If only summary values exist, draw the summary with provenance. Do not fabricate a distribution, trace or extra precision. If evidence is missing, produce only a labeled schematic or available subset and identify what remains unverified.
- Check overlapping coordinates at plotted precision. Use counts, a separate view or multiplicity-aware symbols. Avoid shifts across a decision boundary. Report close calls using unrounded comparisons and enough caption precision. State what a line interpolates and where the model applies.

## Produce and verify

1. Size from the actual insertion width. Without a template, 85 mm single-column and 160 mm wide are starting points. At the printed size try 8–10 pt text, 0.6–1 pt strokes and simple (a), (b) labels. Use dark axes on white. Couple color with shape, hatching, line styles or numbers. Prioritize the journal's specifications.
2. Keep editable sources and project data in the destination project. Use the [commands and examples](references/tools.md) for paired plots, conditional count matrices, a TikZ schematic or a PDF check. Adapt examples to the source and question. Do not edit the installed templates when doing project work.
3. For plots export vector PDF with embedded fonts. Keep the measured resolution of genuine image data. Supply SVG, EPS or raster derivatives when useful or requested. Keep the original revision available. Update captions, figure references and the compiled paper when manuscript integration is in scope.
4. Render color and grayscale proofs at final size, including the inserted page when available. Inspect actual images for clipping, collisions, faint ticks, indistinguishable groups, obscured points, broken glyphs and captions separated from panels. Repair and re-render. The PDF helper tests structure and renders previews. Verify data and visual quality separately.
5. For substantive revisions offer an equal-width before/after comparison when useful. For a reproducible handoff include code, allowed plotting inputs or an extraction path, versions, seed if any and check results. Test in a separate directory when feasible. Respect project release rules. Report scope, files, verification and remaining limitations in the user's language.
