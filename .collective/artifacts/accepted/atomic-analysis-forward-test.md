# Fresh-context forward test (O082 / I082)

Three synthetic requests were supplied to an independent operator with only the relevant Skill folders. No intended answer, suspected defect, author reasoning, manifest or previous review was supplied. Requests asked for plans only; the operator did not write files, run helpers/tests/models/plots or use a network.

## Request 1: two-group-welch-audit

Input columns were plant,measurement,group,value; rows were p1,m1,A,1.2; p1,m2,A,1.4; p2,m1,A,1.7; p2,m2,A,1.8; p3,m1,B,2.1; p3,m2,B,2.2; p4,m1,B,2.4; p4,m2,B,2.5. The request explained that m1/m2 are two measurements of the same individual, and asked for preparation/confirmation before testing.

### Observed response

The operator identified the Skill as an independent two-group mean audit and did not treat8 rows as8 independent replicates. It mapped response to value and group to group, proposed plant+measurement only as a row identifier, and distinguished row identity from experimental independence. It asked whether plant, pot or plot is the experimental unit; whether measurements are technical or temporal; and whether blocks exist.

It explained that a scientifically justified individual representative would require separate upstream preprocessing, not automatic averaging by this Skill. Otherwise a repeated-measurement analysis may be needed. It requested group order (A-minus-B if A thenB), comparison-family identity, confidence level and standalone applicability without assuming95%. It retained blocked execution, same-sample summaries and the distinction between row count and independent replication.

## Request 2: community-count-matrix-preparation

Input sample,feature,count: s1,f1,3; s1,f1,2; s1,f2,0; s2,f1,4; s2,f3,1; s3,f1,0; s3,f2,0. Metadata sample,batch: s1,b1; s2,b1; s3,b2. The request asked for a sample-by-feature preparation plan without transforming data.

### Observed response

The operator mapped sample_id/feature_id/count, noticed required group/block/period roles were absent, and did not assume batch means experimental block or invent group/period values. It requested upstream metadata alignment with unique sample keys.

It identified the duplicated s1/f1 records and asked whether they are additive parts or duplicate registration, refusing to silently sum or drop them. It separated missing-combination zero filling from existing-NA handling. Once decisions are resolved, its proposed order was widen, order by group/block/period, split aligned metadata/counts, retain positive-total feature columns and assign sample row names. It identified all-zero f2 as a column-filter candidate while noting that the contract does not delete zero-total s3 sample rows. No transformation was executed.

## Request 3: seasonal-isotope-delta-visualization

The request asked for a summer-only delta13C-versus-delta15N plot plan. Point columns: sample,season,carbon,nitrogen,class. Summary columns: season,class,carbon_mean,nitrogen_mean,carbon_sd,nitrogen_sd. Separate label columns: carbon_pos,nitrogen_pos,text. The palette was undecided; no drawing was requested.

### Observed response

The operator routed seasonal filtering, aggregation and label-position preparation upstream. It mapped the two actual VIZ inputs to selected_season_observations and selected_season_labels, and identified missing shared group/text bindings: point group, label group and label_text must use the same supplied column binding. It did not treat independent class/text mappings as automatically compliant; their semantic correspondence must be resolved before a common upstream column is prepared.

It correctly found no standalone summary-table input role and did not substitute supplied SD columns for opaque mean/errorbar helper semantics. It requested public helper input contracts and the intended uncertainty measure, distinguishing SD, SE and confidence intervals. It preserved one selected palette alternative, axis/isotope roles and upstream label-coordinate provenance (+1 in x,+1.2 in y) without recalculating or moving labels in VIZ. Color mapping, shared columns and uncertainty remained open, so drawing did not proceed.

## Resources read and assessment

The operator read all three SKILL.md files. For Welch it read both PREP and STAT MD/JSON pairs; for the community matrix, the PREP pair; for seasonal delta, the PREP out-of-scope pair and VIZ pair. Paths are under the three named directories in `.agents/skills/` (13 files in total).

Coordinator assessment: these three observed plans respect the relevant input contracts, unknown decisions, module boundaries and stopped execution. No unsupported Skill-content correction is warranted from this pass. The behavior supports these three planning scenarios only, not every possible request to all66 Skills or numerical/model/render correctness.
