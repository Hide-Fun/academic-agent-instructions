# Analysis family catalog v4 correction ledger

## Reuse and tree grammar

- `op-d20da573ad65da04`: revoked `create-sciname-phylogeny` reuse. The source computes thresholded `label2` at lines 132-142 but the executed layer maps unfiltered `label` at lines 162-168. The replacement is the narrow VIZ-only `unfiltered-support-scientific-name-tree-visualization` family; scientific-name resolution remains upstream.
- `op-4a66843b28f690e0`: narrowed the locator to lines 99-146 and the contract to guild-colored tip points, guild-colored aligned labels, and a data-derived tree scale. No node-support claim remains.

## Unsupported and remapped operations

- `op-e46dd836a1a51255`: blocked. The source renders delta variables at lines 97-203 and 264-289; epsilon fields at lines 61-70 are summary columns, not plot layers.
- `op-2152d9b8fd3f3d20`: replaced plot-padding lines with the actual Cailliez PCoA implementation at `scripts/community_analysis_helpers.R:1980-2098`; module is STAT. The configured correction is statically confirmed by `config/project_community_analysis_contracts.csv:33`.
- `op-a1bdb3b8e626cdaf`: replaced label-renaming lines with the actual four-distance construction at `script/02_fungal_community.R:430-448`; module is PREP.

## Module and parameter corrections

- `op-8022e4fb79d4f73f`: split PREP lines 107-130 from a deterministic STAT split component at lines 131-142. `pre-experimental-isotope-distribution-audit` is now PREP/STAT.
- `op-85b8295f7848997c`: retained `mu_auto=0`, `sigma_myco=1`, and the implemented `sigma_ratio = sd_auto / sd_myco` direction. The family is blocked pending explicit confirmation that the callable contract uses the same ratio direction.

## Fresh static challenge a-m

- `op-2ea800c2af5e831a`: split FASTA ingestion/conversion at lines 7-20 from record-count comparison at lines 24-39; both are PREP.
- `op-85a64d3ce505cca9`: corrected the plot mappings to source columns `sigma_ratio` and `reject_rate`.
- `op-619ed4bd0e5d9f62`, `op-bab23fd89d375214`, `op-bfc4054417d57b06`, `op-fed44b9303368530`, and `op-59f4afb4c9e35d5b`: reclassified the exact blocks as PREP metadata/count aggregation, filter/group/recode, coordinate reshape, isotope mean/SD summary, and presence-absence/label preparation respectively.
- `op-502fed2d7abbc31e` and `op-d3b4dc344cdd613d`: merged as variants of interval-tail outlier filtering; neither supplies grouped-summary or annotation-summary facts.
- `op-2f985d3cb1925966`, `op-3b6c17afb2f35fc6`, `op-4b8bbffa66f47019`, `op-55e729515c39b09e`, `op-5f76297a534b1e07`, `op-919bc983b3fc1567`, `op-ac664d1cbc804aac`, `op-e75037c0660907a8`, `op-f50c3cacacd60605`, `op-f6aef7873bbb7e03`, `op-39c3a52c7a6d8459`, `op-d208af20bdb80230`, `op-0f6d9022ca32a715`, and `op-dc090c438db49640`: blocked because their recorded blocks are narrative, comments, preparation for a different operation, or nonexecuting boundaries rather than the claimed operation.

## Fresh static challenge n-z

- `op-0e886aaae9f4fa8a`: corrected map points to ordinary longitude/latitude `geom_point` input with sample-count sizing, not sf point geometry.
- `op-71d78f166ffa91e1`: renamed to genome-family scope summary and retained only family counts and medians.
- `op-e6a228a113569d41`: split count-matrix preparation (201-209), UMAP preparation/metadata join (210-218), and three UMAP visualizations (220-230).
- `op-ffe7a45ebc430304`: blocked because the locator only emits output messages and no exact adopted phylogeny-aware network preparation was established.
- `op-315dadf584c4d2b9` and `op-557606e49104ed36`: retained the track filename regex without a date filter and the waypoint filename/date variant with unspecified timezone, respectively.
- `op-b5441cb3e0fb02a2`: renamed as habitat-screening helper preparation; the block defines filters, polygon selection, string collapse, positive-area matching, and threshold extraction, not geometry validation.
- `op-8e6bb531bbd03814`: renamed and expanded to an audit of existing stochastic-mapping artifacts; it does not regenerate mappings.
- `op-914e98a5effc0d3a`: split transition-model STAT (40-178) from heatmap VIZ (179-204).
- `op-3f24b4e938d5054b`: retained the complete source-fixed WGCNA, TOM, module, correlation, and p-value settings at lines 753-793.
- `op-7802ba6432e62ff6`: retained six responses, `na.fail`, DHARMa, label EMM/Tukey, and the source defect overwriting project with season; export semantics remain blocked pending correction.
- `op-a636e76264393cc7`: retained the fixed January/August epsilon views, grouping, colors, layers, and +1/+1.2 label offsets.
- `op-4dde89e7853fddce`: retained EvidentialGene NCPU, MAXMEM, and idprefix while explicitly recording that identity/coverage thresholds are absent.
- `op-a6b32d9d81a12db4`, `op-6a2332a5dec59753`, `op-b2d3340721ec3247`, and `op-5f86cc4c027efe2c`: retained exact fastp/QC, seven-pool Trinity, two-lineage BUSCO, and public-index Salmon branches, including the built-but-unused integrated index.

## Remaining limits

- Static source blocks establish implemented operations, not their scientific fitness for a new dataset.
- Blocked and excluded rows provide no implementation facts.
- No original analysis, model, plot, permutation, pipeline, or network operation was executed.
