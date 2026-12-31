# Feature Specification: Reject non-array zones, edges and badges in spec validation

## Problem Statement

A diagram author who runs `build_diagram.py --validate` on a spec with `"zones": null`, `"edges": null` or `"badges": null` gets a Python traceback instead of a validation message, and a spec with `"zones": {}` is reported as valid. The validator in `scripts/spec_schema.py` rejects a wrong type for these 3 keys only when the value is truthy.

## Scope

This change covers the 3 optional-collection type checks in `plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/scripts/spec_schema.py` (keys `zones`, `edges`, `badges`) and new tests in `plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py`. The `nodes` check, the wording of every existing error message, the per-item checks inside each array, the `--validate` success line, and the render path of `build_diagram.py` are unchanged.

## Stakeholders

- Diagram author: writes or generates spec JSON and runs `build_diagram.py --validate`; needs every bad spec reported as a named error on standard error with exit code 1.
- Maintainer: triages validation bug reports; needs tests that fail when a non-array value for one of the 3 keys is accepted or crashes.

## Glossary

- Spec: the JSON object that `build_diagram.py` reads, with a required `nodes` array and optional `zones`, `edges` and `badges` arrays.
- Collection key: one of the 3 optional top-level keys `zones`, `edges`, `badges`.
- Non-array value: any JSON value that is not an array. The 6 values tested per collection key are `null`, `false`, `0`, `""`, `{}` and `"x"`.
- Wrong-type message: the existing error string for a collection key, built as the key in single quotes followed by the words `must be an array`. The zones wrong-type message is `'zones' must be an array`, the edges wrong-type message is `'edges' must be an array`, and the badges wrong-type message is `'badges' must be an array`.
- Failure header: the existing line `Spec validation failed:` that `build_diagram.py --validate` writes to standard error before the error list.
- Base spec: `{"nodes": [{"id": "a", "x": 0, "y": 0, "width": 50, "height": 50}]}`, which `spec_schema.validate()` accepts with 0 errors.
- validate(): `spec_schema.validate(spec)`, which returns a list of error message strings; an empty list means the spec is valid.

## User Scenarios & Testing

### User Story 1 - Bad collection values are reported, not crashed on (Priority: P1)

As a diagram author, I want `build_diagram.py --validate` to name a collection key whose value is not an array so that I can fix the spec JSON without reading a traceback.

**Acceptance Scenarios**:

1. **Given** the base spec plus `"zones": null`, **When** the diagram author runs `build_diagram.py <spec> --validate`, **Then** standard error contains the zones wrong-type message indented by 2 spaces, the exit code is 1, standard output is empty and standard error does not contain `Traceback`.
2. **Given** the base spec plus `"edges": {}`, **When** the maintainer calls validate(), **Then** the returned list holds exactly 1 string, the edges wrong-type message.

### User Story 2 - Missing and empty collections stay valid (Priority: P2)

As a diagram author, I want a spec with an omitted collection key or a collection key set to `[]` to keep passing validation so that specs accepted today are still accepted.

**Acceptance Scenarios**:

1. **Given** the base spec with no `badges` key, **When** the maintainer calls validate(), **Then** the returned list is empty.
2. **Given** the base spec plus `"zones": []`, `"edges": []` and `"badges": []`, **When** the diagram author runs `build_diagram.py <spec> --validate`, **Then** the exit code is 0.

### Edge Cases

- A collection key set to a truthy non-array value such as `"x"` produces the same single wrong-type message as before the change.
- A spec with all 3 collection keys set to `null` produces exactly 3 errors, one wrong-type message per key, in the order `zones`, `edges`, `badges`.
- `"nodes": null` keeps the existing message `spec is missing required 'nodes' array`.
- A collection key holding an array with a non-object item, such as `"zones": [1]`, keeps the existing per-item error for index 0 and gains no wrong-type message.

## Design

```mermaid
flowchart TD
    A[build_diagram.py spec --validate] --> B[spec_schema.validate]
    B --> C{collection key present?}
    C -- no --> D[0 messages for the key]
    C -- yes --> E{value is an array?}
    E -- yes --> F[existing per-item checks]
    E -- no --> G[1 wrong-type message for the key]
    D --> H{error list empty?}
    F --> H
    G --> H
    H -- yes --> I[exit code 0]
    H -- no --> J[failure header and errors on standard error, exit code 1]
```

## Requirements

### Functional Requirements

- FR-001: When the `zones` key is present with a non-array value, validate() shall include the zones wrong-type message in the returned list.
- FR-002: When the `edges` key is present with a non-array value, validate() shall include the edges wrong-type message in the returned list.
- FR-003: When the `badges` key is present with a non-array value, validate() shall include the badges wrong-type message in the returned list.
- FR-004: When exactly 1 collection key of the base spec has a non-array value, validate() shall return a list of exactly 1 message.
- FR-005: When all 3 collection keys have the value `null`, validate() shall return exactly the 3 wrong-type messages in the order `zones`, `edges`, `badges`.
- FR-006: When all 3 collection keys are absent from the base spec, validate() shall return a list of 0 messages.
- FR-007: When all 3 collection keys of the base spec have the value `[]`, validate() shall return a list of 0 messages.
- FR-008: When `build_diagram.py --validate` reads a spec with a non-array value under 1 collection key, build_diagram.py shall exit with code 1.
- FR-009: When `build_diagram.py --validate` reads a spec with a non-array value under 1 collection key, build_diagram.py shall write 0 bytes to standard output.
- FR-010: When `build_diagram.py --validate` reads a spec with a non-array value under 1 collection key, build_diagram.py shall write the wrong-type message of the same collection key to standard error as a line indented by 2 spaces.
- FR-011: When `build_diagram.py --validate` reads a spec with a non-array value under 1 collection key, build_diagram.py shall write 0 occurrences of the string `Traceback` to standard error.
- FR-012: When `build_diagram.py --validate` reads `assets/spec-example.json`, build_diagram.py shall exit with code 0.

## External Interfaces

- Command line: `build_diagram.py <spec> --validate`. No flag is added or renamed; the exit code, standard output and standard error for a non-array collection value change from a traceback or a false "valid" line to the existing validation-failure output.
- Python API: `spec_schema.validate(spec, *, require_coords=False) -> list[str]`. The signature is unchanged; the returned list gains the wrong-type message for falsy non-array values.
- Spec file format: unchanged. `zones`, `edges` and `badges` remain optional arrays.

## Acceptance Criteria

- AC-001 [FR-001] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given the base spec plus `zones` set in turn to each of `null`, `false`, `0`, `""`, `{}` and `"x"`, when the test calls validate(), then the zones wrong-type message is in the returned list for all 6 values.
- AC-002 [FR-002] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given the base spec plus `edges` set in turn to each of `null`, `false`, `0`, `""`, `{}` and `"x"`, when the test calls validate(), then the edges wrong-type message is in the returned list for all 6 values.
- AC-003 [FR-003] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given the base spec plus `badges` set in turn to each of `null`, `false`, `0`, `""`, `{}` and `"x"`, when the test calls validate(), then the badges wrong-type message is in the returned list for all 6 values.
- AC-004 [FR-004] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given the base spec plus 1 collection key set to `null` or `{}`, for each of the 3 collection keys, when the test calls validate(), then the returned list has length 1 and equals a list holding only the wrong-type message of the same key in all 6 cases.
- AC-005 [FR-005] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given the base spec plus `"zones": null`, `"edges": null` and `"badges": null`, when the test calls validate(), then the returned list equals the 3-item list of the zones, edges and badges wrong-type messages in the order zones, edges, badges.
- AC-006 [FR-006] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given the base spec with none of the 3 collection keys, when the test calls validate(), then the returned list equals `[]`.
- AC-007 [FR-007] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given the base spec plus `"zones": []`, `"edges": []` and `"badges": []`, when the test calls validate(), then the returned list equals `[]`.
- AC-008 [FR-008] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given a spec file holding the base spec plus 1 collection key set to `null`, for each of the 3 collection keys, when the test runs `build_diagram.py <file> --validate` as a subprocess, then the return code equals 1 in all 3 runs.
- AC-009 [FR-009] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given a spec file holding the base spec plus 1 collection key set to `null` or `{}`, for each of the 3 collection keys, when the test runs `build_diagram.py <file> --validate` as a subprocess, then standard output equals the empty string in all 6 runs.
- AC-010 [FR-010] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given a spec file holding the base spec plus 1 collection key set to `null`, for each of the 3 collection keys, when the test runs `build_diagram.py <file> --validate` as a subprocess, then standard error has exactly 2 lines, the failure header followed by 2 spaces plus the wrong-type message of the same key, in all 3 runs.
- AC-011 [FR-011] [check: tests -> plugins/cloud-architecture-diagrams/skills/cloud-architecture-diagrams/tests/test_spec_validation.py] Given a spec file holding the base spec plus 1 collection key set to `null`, for each of the 3 collection keys, when the test runs `build_diagram.py <file> --validate` as a subprocess, then the string `Traceback` occurs 0 times in standard error in all 3 runs.
- AC-012 [FR-012] [check: smoke] Given `assets/spec-example.json`, when the gate runs the smoke check, then `build_diagram.py assets/spec-example.json --validate` exits with code 0.

## Success Criteria

### Measurable Outcomes

- 18 of 18 combinations (3 collection keys x 6 non-array values) return the wrong-type message from validate().
- 0 of the 3 `null` runs of `build_diagram.py --validate` print `Traceback`; all 3 exit with code 1 and 0 bytes on standard output.
- 0 of the 17 tests present in `tests/test_spec_validation.py` before the change fail.
- All 5 declared checks (lint, format, types, tests, smoke) pass.

## Assumptions

- "Present and isn't an array" in the issue includes `null`, because the issue names `"zones": null` as the crashing input and JSON `null` loads as Python `None`.
- A non-array collection value yields 1 message for the affected collection key and no per-item messages, because the validator already treats a rejected truthy value as an empty collection for the remaining checks.
- The 6 tested values (`null`, `false`, `0`, `""`, `{}`, `"x"`) stand for every JSON non-array type: null, boolean, number, string and object.
- The issue has no `### Outcome` or `### How we'll know` headings; the prose of the issue states both (message, exit code 1, empty standard output, no traceback, missing key and empty array stay valid), and the spec takes them from there.

## Out of Scope

- The `nodes` check: `"nodes": null` keeps the message `spec is missing required 'nodes' array`.
- New or reworded error messages.
- Validation of any field other than the top-level type of `zones`, `edges` and `badges`.
- The render path of `build_diagram.py` when `--validate` is not passed.
- Documentation, and any file under `factory/`, `.github/` or `.claude/`.

## Revision History

| Version | Date | Change |
|---|---|---|
| 1 | 2026-12-31 | First draft from issue #10 |
| 2 | 2026-12-31 | Spec gate retry: one normative verb per FR and AC line (quoted message text moved to the Glossary), pronouns removed after shall, `## Design` flowchart added |
