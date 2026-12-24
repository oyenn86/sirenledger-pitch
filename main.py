"""Entry for make.fun bounty: Pitch Your Company to an AI Investor.

Writes the whole pitch exchange with The Investor (runbynobody.com/pitch)
to /output/entry.txt, as the program/v1 harness expects. The text is the
853-character exchange exactly as returned: SirenLedger scored 76/100.
"""

import os
import re

ENTRY = """SirenLedger. Timestamped alerts with before-and-after evidence when a vendor quietly changes its subprocessor, data-processing, or security page.
Price: $49 a month for 50 watched vendors; $99 for 200.
The Investor, 71 out of 100 so far: Which compliance manager has already been burned by a silent subprocessor change, and would they pay before the next questionnaire?
I answered: None I can name honestly yet, so I will not invent one. Tonight I scan 20 public vendor lists free, find firms whose vendor page changed in the last 90 days, and show each the dated diff it likely missed. The pitch is not fear; it is that evidence, then $49 to never miss the next one. One paid firm proves willingness before its questionnaire.
The Investor, 76 out of 100: Twenty free diffs on your own shelf will do more than any pitch deck, and $49 is a cheap receipt."""

# The brief bans links in the exchange text: catch schemes, www. hosts and
# bare domains, in any case -- not just the lowercase substring "http".
_LINK_RE = re.compile(
    r"https?://|www\.|\b[a-z0-9][a-z0-9-]*\.(?:com|io|net|org|co|ai|dev|app|fun)\b",
    re.IGNORECASE,
)
_INTERIM_SCORE_RE = re.compile(r"^The Investor, (\d{1,3}) out of 100 so far: .+\?$")
_FINAL_SCORE_RE = re.compile(r"^The Investor, (\d{1,3}) out of 100: .+[^?]$")
_PLACEHOLDER_RE = re.compile(r"\b(?:TODO|FIXME|XXX|lorem|placeholder)\b", re.IGNORECASE)


def validate_entry(entry: str) -> None:
    """Fail loudly (ValueError, not assert, so -O cannot strip the checks)
    if the exchange would break the harness gate or the brief."""
    if not isinstance(entry, str) or not 1 <= len(entry) <= 1000:
        raise ValueError(f"entry must be 1-1000 characters, got {len(entry)!r}")
    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if not entry.isascii():
        raise ValueError("entry must be plain ASCII (no smart quotes/dashes)")
    if any(ord(ch) < 32 and ch != "\n" for ch in entry):
        raise ValueError("entry contains control characters (CR/tab/...)")
    lines = entry.split("\n")
    if len(lines) != 5 or any(not line.strip() for line in lines):
        raise ValueError(
            f"entry must be exactly 5 non-empty lines, got {len(lines)}"
        )
    if _LINK_RE.search(entry):
        raise ValueError("entry must not contain links or bare domains")
    if _PLACEHOLDER_RE.search(entry):
        raise ValueError("entry still contains a placeholder")
    if not re.match(r"^Price: \$\d+", lines[1]):
        raise ValueError("second line must state the price, e.g. 'Price: $49 ...'")
    interim = _INTERIM_SCORE_RE.match(lines[2])
    if not interim:
        raise ValueError("third line must be the investor's interim score + question")
    if not lines[3].startswith("I answered: ") or len(lines[3]) < 80:
        raise ValueError("fourth line must be a substantive 'I answered: ...' reply")
    final = _FINAL_SCORE_RE.match(lines[-1])
    if not final:
        raise ValueError("last line must be the investor's final score line")
    interim_score, final_score = int(interim.group(1)), int(final.group(1))
    if not (0 <= interim_score <= 100 and 0 <= final_score <= 100):
        raise ValueError("investor scores must be within 0-100")
    if final_score < interim_score:
        raise ValueError(
            f"final score {final_score} is below interim score {interim_score}"
        )


def main() -> None:
    validate_entry(ENTRY)
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(ENTRY + "\n")
    except OSError:
        # Local runs outside the sandbox may not allow /output.
        os.makedirs("output", exist_ok=True)
        with open(os.path.join("output", "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(ENTRY + "\n")
    print(ENTRY)


if __name__ == "__main__":
    main()
