# Feature Specification: Excalidraw label at the midpoint of a straight arrow

## Problem Statement

In the `.excalidraw` output, the label of a straight (two-point) arrow is centred on the arrow's end point instead of its midpoint, so the target box covers half of the label on a horizontal arrow and all of the label on a vertical arrow. Issue #12 asks for the label to sit halfway along a straight arrow in every direction.

## Scope

In scope: the position of the arrow label text element that `to_excalidraw()` in `plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/scripts/build_diagram.py` emits for an arrow primitive with exactly 2 points, plus a test file that pins label positions.

Left alone: label positions for arrows with 3 or more points (elbow arrows and waypoint arrows), label width, font size and text attributes, `route()`, `build_primitives()`, `to_drawio()`, and `factory/checks.sh`.

## Stakeholders

- Diagram author: runs `build_diagram.py` on a spec and opens the `.excalidraw` file; needs every straight-arrow label readable without moving it by hand.
- Skill maintainer: reviews and merges the change; needs a test that fails on main at 757850e and passes after the change.

## Glossary

- Arrow primitive: a dict with `"kind": "arrow"`, a `"points"` list of absolute `[x, y]` pairs and a `"label"` string, produced by `build_primitives()` and consumed by `to_excalidraw()` and `to_drawio()`.
- Straight arrow: an arrow primitive whose `points` list has exactly 2 entries.
- Elbow arrow: an arrow primitive with 4 points that `route()` produces when the two anchors differ by more than 8 px on both axes.
- Waypoint arrow: an arrow primitive built from an edge with `waypoints`; its `points` list has 3 or more entries.
- Label element: the Excalidraw element with `"type": "text"` that `to_excalidraw()` appends directly after the arrow element when the arrow primitive has a non-empty `label`.
- Label width: `max(8, len(label) * 12 * 0.55)`; 33 for the label `Query`.
- Midpoint: for points `(x1, y1)` and `(x2, y2)`, the point `((x1 + x2) / 2, (y1 + y2) / 2)`.

## User Scenarios & Testing

### User Story 1 - Straight-arrow labels sit halfway along the arrow (Priority: P1)

As a diagram author, I want the label of a straight arrow placed at the arrow's midpoint in the `.excalidraw` file so that the target box does not cover the label.

**Acceptance Scenarios**:

1. **Given** an arrow primitive with points `[[100, 200], [500, 200]]` and label `Query`, **When** `to_excalidraw()` serializes the primitive, **Then** the label element has `x` = 283.5 and `y` = 182.
2. **Given** an arrow primitive with points `[[300, 100], [300, 500]]` and label `Query`, **When** `to_excalidraw()` serializes the primitive, **Then** the label element has `x` = 283.5 and `y` = 282.

### User Story 2 - Other arrow labels and the draw.io output stay unchanged (Priority: P2)

As a skill maintainer, I want elbow labels, waypoint labels and the `.drawio` output pinned by tests so that the fix for straight arrows moves nothing else.

**Acceptance Scenarios**:

1. **Given** an arrow primitive with points `[[100, 200], [300, 200], [300, 400], [500, 400]]` and label `Query`, **When** `to_excalidraw()` serializes the primitive, **Then** the label element has `x` = 283.5 and `y` = 382.
2. **Given** an arrow primitive with points `[[100, 200], [500, 200]]` and label `Query`, **When** `to_drawio()` serializes the primitive, **Then** the edge cell has `value="Query"`, source point (100, 200) and target point (500, 200).

### Edge Cases

- Straight arrow drawn right to left (`[[500, 200], [100, 200]]`): the label element has the same `x` = 283.5 and `y` = 182 as the left-to-right arrow.
- Straight arrow drawn bottom to top (`[[300, 500], [300, 100]]`): the label element has the same `x` = 283.5 and `y` = 282 as the top-to-bottom arrow.
- Straight arrow whose end points differ by 8 px or less on one axis (`route()` still returns 2 points): the label element is centred on the midpoint of both axes, by the same rule as FR-001 and FR-002.
- Arrow primitive with an empty `label`: `to_excalidraw()` emits no label element, as on main.
- Waypoint arrow with 3 points (`[[100, 200], [300, 120], [500, 200]]`): the label element stays on the second point, `x` = 283.5 and `y` = 102.

## Requirements

### Functional Requirements

- FR-001: When `to_excalidraw()` serializes an arrow primitive with exactly 2 points and a non-empty label, the system shall set the label element's `x` to the midpoint x minus half the label width.
- FR-002: When `to_excalidraw()` serializes an arrow primitive with exactly 2 points and a non-empty label, the system shall set the label element's `y` to the midpoint y minus 18.
- FR-003: When `to_excalidraw()` serializes an arrow primitive with 4 points and a non-empty label, the system shall position the label element at the third point's x minus half the label width and the third point's y minus 18.
- FR-004: When `to_excalidraw()` serializes an arrow primitive with 3 points and a non-empty label, the system shall position the label element at the second point's x minus half the label width and the second point's y minus 18.
- FR-005: When `to_drawio()` serializes an arrow primitive with exactly 2 points and a non-empty label, the system shall emit 1 edge `mxCell` whose `value` is the label, whose `sourcePoint` is the first point and whose `targetPoint` is the second point.
- FR-006: When `build_diagram.py` renders `assets/spec-example.json` with `--out-prefix`, the system shall write a non-empty `.excalidraw` file.

## External Interfaces

- `.excalidraw` file format: the `x` and `y` of the label text element for a two-point arrow change; no element is added or removed and no other field changes.
- `.drawio` file format: none.
- Command line flags of `build_diagram.py`: none.
- Spec JSON schema (`scripts/spec_schema.py`): none.

## Acceptance Criteria

All test paths are relative to the repo root. In each line, "the label element" is the `text` element that follows the arrow element in the `elements` list of the parsed `to_excalidraw()` output, and the primitive list passed in holds only the arrow primitive described.

- AC-001 [FR-001] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[100, 200], [500, 200]]` and label `Query`, when `to_excalidraw()` serializes the primitive, then the label element's `x` equals 283.5.
- AC-002 [FR-002] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[100, 200], [500, 200]]` and label `Query`, when `to_excalidraw()` serializes the primitive, then the label element's `y` equals 182.
- AC-003 [FR-001] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[300, 100], [300, 500]]` and label `Query`, when `to_excalidraw()` serializes the primitive, then the label element's `x` equals 283.5.
- AC-004 [FR-002] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[300, 100], [300, 500]]` and label `Query`, when `to_excalidraw()` serializes the primitive, then the label element's `y` equals 282.
- AC-005 [FR-001] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[500, 200], [100, 200]]` and label `Query`, when `to_excalidraw()` serializes the primitive, then the label element's `x` equals 283.5.
- AC-006 [FR-002] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[300, 500], [300, 100]]` and label `Query`, when `to_excalidraw()` serializes the primitive, then the label element's `y` equals 282.
- AC-007 [FR-003] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[100, 200], [300, 200], [300, 400], [500, 400]]` and label `Query`, when `to_excalidraw()` serializes the primitive, then the label element's `(x, y)` equals (283.5, 382).
- AC-008 [FR-004] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[100, 200], [300, 120], [500, 200]]` and label `Query`, when `to_excalidraw()` serializes the primitive, then the label element's `(x, y)` equals (283.5, 102).
- AC-009 [FR-005] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_arrow_label_position.py] Given an arrow primitive with points `[[100, 200], [500, 200]]` and label `Query`, when `to_drawio()` serializes the primitive and the XML is parsed, then exactly 1 `mxCell` with `edge="1"` exists and that cell has `value="Query"`, a `sourcePoint` at (100, 200), a `targetPoint` at (500, 200) and 0 `mxPoint` children inside `Array`.
- AC-010 [FR-006] [check: smoke] Given `assets/spec-example.json`, when `build_diagram.py` renders the spec with `--out-prefix`, then the `.excalidraw` file exists with a size above 0 bytes.

## Success Criteria

### Measurable Outcomes

- On main at 757850e, 4 of the 10 acceptance lines fail (AC-001, AC-004, AC-005 and AC-006); after the change all 10 pass.
- All 5 declared checks (`lint`, `format`, `types`, `tests`, `smoke`) pass with `bash factory/checks.sh`.
- `to_drawio()` has 0 changed lines in the diff.
- The 3 existing tests in `tests/test_serializers.py` pass unmodified.

## Assumptions

- A straight arrow is identified by having exactly 2 points, because `route()` returns 2 points only when no waypoints are given and the anchors differ by 8 px or less on at least one axis; a waypoint arrow always has 3 or more points.
- "The same small upward offset as today" means the existing 18 px subtracted from the label element's `y`; the 18 px offset applies to vertical arrows too, as the issue lists the line through a vertical arrow's label as out of scope.
- Label width stays `max(8, len(label) * 12 * 0.55)` at font size 12, so `Query` is 33 wide and a label centred on x = 300 has `x` = 283.5.
- Tests build arrow primitives by hand with the 7 keys `build_primitives()` sets (`kind`, `points`, `color`, `start_head`, `end_head`, `label`, `dashed`), so no icon lookup or network access is needed.
- The issue's count of 4 wrong labels out of 6 in `gcp-spec-example.json` was not verified and no acceptance line depends on that count.
- The count of 4 acceptance lines failing on main is derived from reading `to_excalidraw()`, not from a test run; AC-002 and AC-003 pass on main because the end point and the midpoint share that coordinate.

## Out of Scope

- Label positions on elbow arrows and waypoint arrows, beyond pinning the current positions.
- The arrow line running through the label of a vertical arrow.
- Text wrapping of labels.
- Binding arrows to boxes (`startBinding`, `endBinding`).
- Any change to the `.drawio` output or to `factory/checks.sh`.

## Revision History

| Version | Date | Change |
|---|---|---|
| 1 | 2027-01-02 | First draft from issue #12 |
