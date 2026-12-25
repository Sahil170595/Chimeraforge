"""Run the documented simulation examples through the installed wheel."""

import json
from pathlib import Path
import subprocess
import sys

from chimeraforge.replay import replay_prefix_pages

EXAMPLES = Path(__file__).resolve().parents[1] / "examples/replay"


def run(command: str) -> dict:
    example = EXAMPLES / f"{command}.json"
    output = subprocess.check_output(
        [sys.executable, "-I", "-m", "chimeraforge", "replay", command, str(example)],
        cwd=EXAMPLES,
        timeout=60,
    )
    result: dict = json.loads(output)
    assert result["kind"] == command
    return result


def main() -> None:
    pages = run("prefix-pages")
    assert pages == replay_prefix_pages(EXAMPLES / "prefix-pages.json")
    assert [row["pages"] for row in pages["timeline"]] == [2, 3, 3, 2, 4, 4, 3, 0]
    assert pages["peak_bytes"] == 128 and pages["peak_private_bytes"] == 224


if __name__ == "__main__":
    main()
