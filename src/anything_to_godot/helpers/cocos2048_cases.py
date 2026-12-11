"""Generate deterministic cases from the compiled upstream C++ oracle."""

import json
from pathlib import Path
import random
import subprocess


def write_cases(reference: list[str], output: Path) -> list[dict]:
    rng = random.Random(20261112)
    boards = [[0] * 16, [2, 2, 2, 2] + [0] * 12, [2, 2, 4, 4] + [0] * 12,
              [2, 4, 8, 16] * 4, [2] * 16, [0, 0, 0, 2] + [0] * 12,
              [2048, 2048, 0, 0] + [0] * 12]
    boards += [[rng.choice([0, 0, 0, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024])
                for _ in range(16)] for _ in range(1000)]
    directions = ["left", "right", "up", "down"]
    cases = [{"before": board, "direction": direction} for board in boards for direction in directions]
    inputs = "\n".join(str(directions.index(case["direction"])) + " " +
                       " ".join(map(str, case["before"])) for case in cases) + "\n"
    result = subprocess.run(reference, input=inputs, capture_output=True,
                            encoding="utf-8", check=True, timeout=60)
    lines = result.stdout.splitlines()
    if len(lines) != len(cases):
        raise ValueError("Oracle returned an unexpected number of cases.")
    for case, line in zip(cases, lines):
        values = list(map(int, line.split()))
        if len(values) != 19:
            raise ValueError("Oracle returned a malformed case.")
        case.update(changed=bool(values[0]), score=values[1], over=bool(values[2]), after=values[3:])
    output.write_text(json.dumps(cases), encoding="utf-8")
    return cases
