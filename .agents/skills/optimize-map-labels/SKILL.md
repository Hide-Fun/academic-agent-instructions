---
name: optimize-map-labels
description: Adjust crowded map labels from a map and coordinate table, preserving point locations and returning revised label coordinates.
---

# Optimize Map Labels

## Overview

Revise point-label positions for map figures while preserving point locations. Prefer direct labels near points, use leader lines only for crowded sites, and make the output actionable as a coordinate table the user can feed back into plotting code.

## Workflow

1. Identify the required inputs: a map PDF/image and a CSV/table containing point coordinates and, when present, current label coordinates.
2. Inspect both sources before proposing coordinates. Confirm the coordinate system and column meanings; do not assume whether values are longitude/latitude, projected coordinates, or plotting coordinates.
3. Preserve point coordinates exactly. Only change label coordinates, leader-line flags, text alignment, or related label metadata.
4. Classify labels by crowding. Keep isolated labels close to their point without leader lines; move dense or ambiguous labels farther away with leader lines.
5. Prefer label offsets that move away from dense point clusters and, for coastal maps, toward the sea/offshore side when this can be inferred from the figure.
6. Avoid label-label overlaps, label-point overlaps, leader-line crossings, and labels covering important coastlines, islands, map panels, scale bars, legends, or axes.
7. Return a revised table. Preserve original columns where possible and add clearly named fields such as `label_x_new`, `label_y_new`, `leader_line`, `hjust`, `vjust`, and `reason` when the existing schema lacks equivalents.
8. Verify visually whenever possible by rendering or plotting an overlay. If visual verification is incomplete, mark high-risk labels and explain the remaining uncertainty.

## Placement Heuristics

- Treat labels as annotations, not data points. The data location stays fixed.
- Use small offsets for unambiguous sites. Large offsets require a leader line.
- Prefer cardinal or diagonal offsets that keep labels readable in the figure's existing typography.
- For clustered labels, spread labels radially or along the available empty margin instead of stacking them in one direction.
- If a map has multiple panels or clades, optimize within each panel separately.
- Keep label ordering and spelling unchanged. Do not rename sites unless the user asks.
- When multiple placements are plausible, choose the one that makes point-label correspondence easiest to audit visually, not merely the one with minimal displacement.

## Output Requirements

Provide:

- a revised CSV or Markdown table with one row per label;
- a short note on the most important moved labels;
- any assumptions about coordinates, map orientation, and sea/offshore direction;
- a visual QA note stating whether an overlay was inspected.

Do not present the result as final if the map or coordinate schema was not inspected. Ask for the missing map/table only when the task cannot be completed from available files.

## Browser handoff

Only when the user requests the ChatGPT browser workflow, read [browser handoff](references/browser-handoff.md). Local placement work needs only the map, coordinate table and visual verification above.
