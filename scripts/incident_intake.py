"""Render a reviewed, local incident summary as a human-triage issue draft.

This tool does not contact Azure or GitHub and does not create an issue or PR.
"""

import argparse
import html
import json
import pathlib
import re
import sys
import unicodedata

FIELDS = {"incident_id", "summary", "impact", "observation", "reproduction", "acceptance"}
MAX_INPUT_BYTES = 8192
MAX_FIELD_CHARS = 500
MARKDOWN = re.compile(r"([\\`*_{}\[\]()#+.!|>~@-])")


def validate(value):
    if not isinstance(value, dict) or set(value) != FIELDS:
        raise ValueError("input must contain exactly the documented fields")
    for text in value.values():
        if (
            not isinstance(text, str)
            or not text.strip()
            or len(text) > MAX_FIELD_CHARS
            or any(unicodedata.category(char).startswith("C") for char in text)
        ):
            raise ValueError("each field must be a nonempty single line of at most 500 characters")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", value["incident_id"]):
        raise ValueError("incident_id must be a short opaque identifier")


def escape(text):
    return MARKDOWN.sub(r"\\\1", html.escape(text.strip(), quote=True))


def render(value):
    validate(value)
    item = {key: escape(text) for key, text in value.items()}
    return (
        f"# Human review draft: {item['summary']}\n\n"
        "Do not publish without a human privacy and security review. "
        "This is not evidence that an incident or integration is verified.\n\n"
        "### Priority\n\np1\n\n"
        "### Likely files\n\nTo be determined by a person.\n\n"
        "### Steps to reproduce\n\n"
        f"Incident reference: {item['incident_id']}\n\n"
        f"Reported impact: {item['impact']}\n\n"
        f"Reported observation: {item['observation']}\n\n"
        f"Reproduction to validate: {item['reproduction']}\n\n"
        "### Acceptance criteria\n\n"
        f"- Human to validate: {item['acceptance']}\n"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=pathlib.Path, help="local reviewed JSON summary, not raw telemetry")
    args = parser.parse_args(argv)
    try:
        with args.input.open("rb") as source:
            data = source.read(MAX_INPUT_BYTES + 1)
        if len(data) > MAX_INPUT_BYTES:
            raise ValueError("input exceeds 8192 bytes")
        document = json.loads(data.decode("utf-8"))
        output = render(document)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
        # Do not echo input or paths: they could contain private incident data.
        print(f"Cannot render incident draft: {type(error).__name__}", file=sys.stderr)
        return 2
    print(output, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
