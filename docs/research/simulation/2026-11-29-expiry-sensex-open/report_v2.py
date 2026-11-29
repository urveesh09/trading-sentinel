"""Run the frozen report with one lookup corrected. Found after scoring, before any output.

The frozen report() asks EN584's saved books for "<source>|0.25|1|0|0|0"; their
key is "<source>|0.25|1|0|0". It crashed there and wrote nothing. This wrapper
only adds that alias when those saved files are read. promptfill.py, freeze.json
and every scored book are unchanged.

    python -B report_v2.py <new.json>
"""
import sys

import promptfill as P

BASE = "|0.25|1|0|0"
frozen_read = P.read


def read(path):
    value = frozen_read(path)
    if path.parent.name == "benchmark-books":
        value["books"].update({k + "|0": v for k, v in list(value["books"].items()) if k.endswith(BASE)})
    return value


if __name__ == "__main__":
    P.read = read
    P.report(sys.argv[1])
