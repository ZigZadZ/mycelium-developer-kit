"""Compare bounded, flat data contracts before changing an import feed."""

import argparse
import hashlib
import json
from pathlib import Path

MAX_SPEC_BYTES = 32768
KINDS = {"string", "integer", "number", "boolean"}
OPTIONS = {"trim_strings", "normalize_unicode", "remove_duplicates"}


def _unique_object(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return value


def load(path):
    with path.open("rb") as handle:
        raw = handle.read(MAX_SPEC_BYTES + 1)
    if not raw or len(raw) > MAX_SPEC_BYTES:
        raise ValueError("Contract must be 1 to 32768 bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)


def _normalize(value):
    fields = {"schema", "required_fields"}
    if type(value) is not dict or not fields <= value.keys() <= fields | {"options"}:
        raise ValueError("Expected schema, required_fields and optional options")
    schema, required, options = value["schema"], value["required_fields"], value.get("options", {})
    if type(schema) is not dict or not 1 <= len(schema) <= 100 or any(
        type(name) is not str or not 1 <= len(name) <= 120 or not name.isprintable()
        or name.strip() != name or type(kind) is not str or kind not in KINDS
        for name, kind in schema.items()
    ):
        raise ValueError("Expected 1 to 100 named columns with supported primitive types")
    if (type(required) is not list or any(type(name) is not str or name not in schema for name in required)
            or len(set(required)) != len(required)):
        raise ValueError("Required columns must be distinct and declared in schema")
    if type(options) is not dict or any(key not in OPTIONS or type(value) is not bool
                                       for key, value in options.items()):
        raise ValueError("Unsupported processing option")
    return {"schema": schema, "required_fields": sorted(required),
            "options": {key: options.get(key, False) for key in sorted(OPTIONS)}}


def _digest(value):
    content = json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    return hashlib.sha256(content.encode("ascii")).hexdigest()


def compare(previous, proposed):
    """Classify exact changes and gate promotion pending explicit compatibility review."""
    before, after = _normalize(previous), _normalize(proposed)
    old, new = before["schema"], after["schema"]
    old_required, new_required = set(before["required_fields"]), set(after["required_fields"])
    changes = []
    for column in sorted(old.keys() | new.keys()):
        old_field = {"type": old[column], "required": column in old_required} if column in old else None
        new_field = {"type": new[column], "required": column in new_required} if column in new else None
        if old_field != new_field:
            changes.append({"column": column, "before": old_field, "after": new_field})
    option_changes = [
        {"option": key, "before": before["options"][key], "after": after["options"][key]}
        for key in before["options"] if before["options"][key] != after["options"][key]
    ]
    header_changed = old.keys() != new.keys()
    risk = []
    if header_changed:
        risk.append("exact_csv_header_changed")
    if new_required - old_required:
        risk.append("new_presence_requirements")
    if old_required - new_required:
        risk.append("output_presence_guarantee_relaxed")
    if any(old[column] != new[column] for column in old.keys() & new.keys()):
        risk.append("field_type_changed")
    if option_changes:
        risk.append("processing_behavior_changed")
    return {
        "format": "mycelium.flat-contract-comparison/1",
        "previous_contract_sha256": _digest(before), "proposed_contract_sha256": _digest(after),
        "status": "review_required" if changes or option_changes else "unchanged",
        "column_changes": changes, "option_changes": option_changes, "review_reasons": risk,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("proposed", type=Path)
    args = parser.parse_args()
    try:
        report = compare(load(args.previous), load(args.proposed))
    except (OSError, UnicodeError, ValueError, RecursionError) as error:
        parser.exit(1, f"Contract comparison failed: {error}\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 2 if report["status"] == "review_required" else 0


if __name__ == "__main__":
    raise SystemExit(main())
