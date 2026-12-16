"""Compare declared CI environments; no checks execute outside this process."""
import argparse
import json
import sys
from pathlib import Path

KEYS = ("commit", "fixture", "toolchain", "suite")
RESULTS = {"pass", "fail", "incomplete"}

def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result

def receipt(raw):
    if not isinstance(raw, dict) or set(raw) != {"cached", "clean"}:
        raise ValueError("expected cached and clean manifests")
    cached, clean = raw["cached"], raw["clean"]
    for run in (cached, clean):
        if not isinstance(run, dict) or set(run) != {*KEYS, "result"}:
            raise ValueError("invalid manifest fields")
        if any(not isinstance(v, str) or not v or v.strip() != v for v in run.values()):
            raise ValueError("manifest fields must be nonblank trimmed strings")
        if run["result"] not in RESULTS:
            raise ValueError("unrecognized result")
    drift = [k for k in KEYS if cached[k] != clean[k]]
    a, b = cached["result"], clean["result"]
    if drift:
        status = "INCOMPARABLE"
    elif "incomplete" in (a, b):
        status = "INCOMPLETE"
    elif a != b:
        status = "DIVERGENCE"
    elif a == "fail":
        status = "BOTH_FAIL"
    else:
        status = "BOTH_PASS"
    return {"status": status, "mismatched_fields": drift,
            "cached_result": a, "clean_result": b}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    args = p.parse_args()
    try:
        r = receipt(json.loads(args.manifest.read_text(encoding="utf-8"),
                               object_pairs_hook=pairs))
    except (ValueError, OSError, RecursionError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(r, indent=2))
    return 0 if r["status"] == "BOTH_PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
