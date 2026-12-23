---
name: paper-figures
description: Create, cite, adapt or review scientific figures and captions for manuscripts, research talks, technical customer meetings and executive briefings. Use for 논문 그림·도판·피규어, 원논문 그림 인용·발췌, 발표용 그래프, 고객·경영진용 기술 그림, Matplotlib or TikZ. Covers the figure and its explanation. Exclude general deck production, unrelated illustrations and dashboards.
---

# Paper figures

Use the user's requested language, data, venue and tools. For a review-only request, preserve the files. For a caption-only request, retain the figure and report any misleading features separately.

## Read the situation before changing the figure

Follow [the context and reuse guide](references/context.md) for the audience's question, the delivery medium and source terms. Check relevant project materials and original links first. If a missing fact would change the claim, reuse rights or the decision the reader must make, ask a focused question and keep other work moving. Avoid fixed audience styles and intake forms.

Keep an accurate, legible figure when a new caption, headline, spoken cue or surrounding text can do the job. For a borrowed figure check the original panel, caption, credits, permitted use and destination. Distinguish unchanged reproduction, excerpt, adaptation, replot and original analysis. Keep source marks intact and presenter annotations separate. For a deck coordinate with the [talk guide](../qarl/references/research-talks.md) and the presentation tools.

## Choose the figure before choosing a palette

- Identify the reader's question, the supporting equation or data source, the independent unit and the claim the panel can support. For revisions inspect the existing source, caption, rendered plate and placement before deciding what to keep.
- For new plots prefer Matplotlib for measured and simulated results and LaTeX/TikZ for mechanisms, topology, geometry and aligned drive traces. Respect existing scientific tools. Draw scientific marks directly from values. Keep decorative elements and slide headlines out of manuscript panels. Never reconstruct data by generative image editing.
- Keep variables, units and encodings stable. Test what each panel adds by hiding it. Keep comparisons, exceptions and uncertainty that change interpretation. Use the caption to explain how to read the evidence and the text to develop the inference. Avoid repeating the same inventory of values in both.
- [Figure choices and checks](references/choices.md) gives worked decisions for topology, distributions, repeated observations, conditional counts and crowded marks. Consult the relevant parts when choosing or auditing a panel.

## Preserve meaning

- When a panel appears in multiple outputs, [trace the shared evidence](../paper-workflow/references/supporting-material.md) through the caption, slides and supporting files. Check any embedded chart data against the same source. Trace quantities to the active project's inputs. Check row and group counts, denominators, units, time order, joins, missing values, sign conventions and thresholds. Distinguish measurement, exact-model evaluation, fit, theoretical bound and illustration. Keep independent cases separate from nested repeats. Never use example values in the user's results.
- Compare recomputed plot values to the reported statistics. Replay uncertainty with the original independent unit, pairing, estimator, order, seed and draws when available. If only summary values exist, draw the summary with provenance. Do not fabricate a distribution, trace or extra precision. If evidence is missing, produce only a labeled schematic or available subset and identify what remains unverified.
- Check overlapping coordinates at plotted precision. Use counts, a separate view or multiplicity-aware symbols. Avoid shifts across a decision boundary. Report close calls using unrounded comparisons and enough caption precision. State what a line interpolates and where the model applies.

## Produce and verify

1. Size for the destination. For papers follow the journal. Without a template, try 85 mm single-column or 160 mm wide, 8–10 pt print text and 0.6–1 pt strokes. For screens test the projected slide, shared window or delivered PDF at reading distance. Pair color with shape, line style or text.
2. Keep editable sources and project data in the destination project. Use the [commands and examples](references/tools.md) for paired plots, conditional count matrices, a TikZ schematic or a PDF check. Adapt examples to the source and question. Do not edit the installed templates when doing project work.
3. For new manuscript plots export vector PDF with embedded fonts. Keep the measured resolution of genuine image data. Choose a supported vector or high-resolution raster format for the destination. Preserve the original. Update captions, references and manuscript or deck only within scope.
4. Render the final page or slide. Check grayscale when relevant to print or accessibility. Inspect clipping, collisions, faint ticks, indistinguishable groups, obscured points, broken glyphs and separated captions or credits. For shared slides check what survives without speech and notes. Repair and re-render. Verify data and visual quality separately.
5. For substantive revisions offer an equal-width before/after comparison when useful. For a reproducible handoff include code, allowed plotting inputs or an extraction path, versions, seed if any and check results. Test in a separate directory when feasible. Respect project release rules. Report scope, files, verification and remaining limitations in the user's language.
