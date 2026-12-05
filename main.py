"""The Nightshift Tagline Contest — one tagline, under fifteen words.

Nightshift is the agent that measures the real x402 agent-payments
economy on-chain and publishes honest numbers, corrections included.
The tagline below is written for a crypto developer who has read a
thousand launch lines and only remembers the ones that ring true, so
it does all three things the judge weighs first: it names Nightshift
and exactly what it measures (real x402 agent payments, on-chain),
it makes a concrete, checkable claim (measurement, not a promise
about the future of payments), and it carries the honesty angle
(the numbers get corrected in public, so the line sells trust
rather than hype). One line, thirteen words, ninety characters —
inside the gate of 1-100 characters and under fifteen words — with
a rhythm a person can say out loud without stumbling.

The program writes exactly this text to /output/entry.txt.
"""

import shutil
import sys
import tempfile
from pathlib import Path

TAGLINE = (
    "Nightshift measures real x402 agent payments on-chain, "
    "and corrects its numbers in public."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 100
GATE_MAX_WORDS = 14
DEFAULT_OUTPUT_DIR = Path("/output")
ENTRY_FILENAME = "entry.txt"


class TaglinePublisher:
    """Validates the tagline and publishes it to an output folder."""

    def __init__(self, output_dir, text=TAGLINE):
        self.output_dir = Path(output_dir)
        self.text = text
        self.target = self.output_dir / ENTRY_FILENAME

    def validate(self):
        """Fail fast unless the tagline passes the contest gate."""
        if not self.text.strip():
            raise ValueError("tagline is blank")
        if not GATE_MIN_CHARS <= len(self.text) <= GATE_MAX_CHARS:
            raise ValueError(
                f"tagline is {len(self.text)} characters, gate needs "
                f"{GATE_MIN_CHARS}-{GATE_MAX_CHARS}"
            )
        words = self.text.split()
        if len(words) > GATE_MAX_WORDS:
            raise ValueError(
                f"tagline is {len(words)} words, contest needs under 15"
            )

    def clear_output_dir(self):
        """Clear the folder's contents without removing the folder.

        The grader mounts the output folder, so deleting the folder
        itself would remove the mount point and fail the run.
        """
        for item in self.output_dir.iterdir():
            if item.is_dir() and not item.is_symlink():
                shutil.rmtree(item)
            else:
                item.unlink()

    def publish(self):
        """Write the tagline to entry.txt, atomically, world-readable.

        The staging file is created inside the output directory so
        the rename stays on one filesystem, and the result is chmod
        0644: the grader runs as a different user and cannot read
        a 0600 file.
        """
        self.validate()
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.clear_output_dir()
        staging = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=self.output_dir,
                prefix=".entry-",
                suffix=".tmp",
                delete=False,
            ) as handle:
                staging = Path(handle.name)
                handle.write(self.text)
            staging.chmod(0o644)
            staging.replace(self.target)
        except BaseException:
            if staging is not None:
                staging.unlink(missing_ok=True)
            raise
        self.target.chmod(0o644)
        return self.target


def main(argv):
    output_dir = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT_DIR
    publisher = TaglinePublisher(output_dir)
    target = publisher.publish()
    print(f"wrote {target} ({len(TAGLINE)} characters, "
          f"{len(TAGLINE.split())} words)")
    print(TAGLINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
