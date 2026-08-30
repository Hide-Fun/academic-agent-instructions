# 対象範囲

Filter reference candidates and select them deterministically across classes and genera using species-first ordering. Use when choosing diversity-preserving outgroups from already supplied records.

# 入力契約

Supply reference_records using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Parse candidate taxonomy

- 入力：reference_records
- 操作：Apply parse_taxonomy_path to each supplied header; retain the helper as a callable boundary rather than inventing its internal parser.
- 出力：taxonomy_records
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Filter the required high-rank lineage

- 入力：taxonomy_records
- 操作：Retain records whose parsed phylum equals the declared lineage.
- 出力：lineage_candidates
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Filter eligible classes

- 入力：lineage_candidates
- 操作：Retain records whose class occurs in the declared class list.
- 出力：class_candidates
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Exclude unidentified genera

- 入力：class_candidates
- 操作：Discard empty or unclassified genus values.
- 出力：identified_genus_candidates
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Apply sequence-length bounds

- 入力：identified_genus_candidates
- 操作：Retain records with length at least the minimum and at most the maximum.
- 出力：eligible_records
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Partition candidates by class and genus

- 入力：eligible_records
- 操作：Group records by class and then genus, preserving records for subsequent deterministic ordering.
- 出力：stratified_candidates
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

## PREP-07 Rank records within each genus

- 入力：stratified_candidates
- 操作：Sort records lexicographically by identified-species priority, order, family, species, absolute length deviation and record identifier.
- 出力：ranked_genus_records
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-07`

## PREP-08 Prioritize first species occurrences

- 入力：ranked_genus_records
- 操作：Stable-partition each genus into the first encountered record for each species followed by repeated-species records.
- 出力：species_prioritized_records
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-08`

## PREP-09 Order genera within class

- 入力：species_prioritized_records
- 操作：Sort genera by the order and family of their first ranked record and then by genus.
- 出力：ordered_genera
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-09`

## PREP-10 Select by genus round robin

- 入力：ordered_genera; species_prioritized_records
- 操作：Iterate the declared classes in order and select one record per genus per round until the class quota is reached or all genera are exhausted; no random sampling occurs.
- 出力：selected_records
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-10`

## PREP-11 Annotate selection for all candidates

- 入力：eligible_records; selected_records
- 操作：Return one audit row per candidate with identifier membership flag, parsed ranks, sequence length and original header.
- 出力：selection_audit
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-11`

# 出力契約

Return selected_records, selection_audit. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Sequence retrieval, phylogenetic inference, stochastic sampling and automatic quota choice are excluded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
