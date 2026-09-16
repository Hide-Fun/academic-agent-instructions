## Interpretation checklist

- Are the query sequences monophyletic or at least concentrated within the focal taxon?
- Are the closest non-query neighbors consistent with the claimed taxon, or do they support an alternative explanation?
- Are the supporting references high-confidence, or are they mostly self-referential GenBank labels?
- Do named literature-backed references and SH-only references support the same placement, or do they point to different interpretations?
- Are the 2 outgroups outside the focal clade and suitable for stable rooting, rather than arbitrarily distant or mislabeled?
- Are the key internal branches supported strongly enough after applying fixed support thresholds, rather than relying on unsupported topology?
- Does the nutritional mode claim come from direct evidence, or is it inferred only from taxonomy?
- Is ecology-mode sampling balanced enough that ErM, EcM, or OrM enrichment is not just an artifact of the reference panel?
- Are short or gap-heavy query sequences shifting position across reasonable reference sets or sensitivity analyses?
- Does pruning change the apparent conclusion? If yes, rely on the full tree first.

## Failure modes to surface explicitly

- BLAST recall can miss divergent but relevant references when the taxon name is absent from subject labels.
- `pident > 90` and `qcov > 90` are heuristic thresholds, not validation thresholds.
- Dense near-duplicate references can make a taxon appear more stable than it is.
- A named outgroup pair may be unavailable or may fail to behave as a monophyletic outgroup.
- Literature may mention relevant taxa but omit retrievable accession numbers, forcing heavier reliance on SH representatives.
- Ecology-mode sampling can be imbalanced and distort apparent stability within Sebacinaceae or Serendipitaceae.
- Short ITS fragments can leave query sequences with more than 50% gaps or ambiguity after alignment, making placements unstable.
- A single-marker ITS tree may be insufficient for species-level claims in difficult groups.
- Public database labels can lag behind current taxonomy or propagate earlier misidentifications.

