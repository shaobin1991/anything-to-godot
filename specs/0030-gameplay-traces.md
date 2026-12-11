# 0030: Ordered gameplay trace comparison

English | [简体中文](0030-gameplay-traces.zh-CN.md)

Status: implemented source-distribution helper. See [usage](../docs/gameplay-traces.md).

Accept independent JSON files with nonempty ordered `frames` arrays of observation objects, a new output file, optional top-level approximate fields and a finite nonnegative absolute tolerance. Compare every observation key and nested value; require equal keys, record/list lengths and order. Numeric JSON representations compare by value, booleans by type and value. Only explicit approximate fields permit numeric error; all other values are exact. Reject unknown approximate fields, malformed/empty input and nonfinite numbers. The CLI refuses existing output and self-comparison.

Record pass/fail, frame counts, total differences, first 20 differences, approximate fields, tolerance, worst approximate numeric error and both input hashes. Compare only frames; report that unobserved behavior and input authenticity require independent evidence. A mismatch must return nonzero and a diagnostic report; a match returns zero. Invalid inputs must not publish a report.

Acceptance covers integer/float representation, boolean/number distinction, numeric tolerance that cannot hide a discrete event mismatch, reordered/missing/extra observations or keys, invalid traces and invalid tolerance configuration. Native gameplay acceptance uses independently captured engine and Godot observations, with recorded inputs/random tape and a deliberate failing control. Running this comparator alone is not native acceptance.
