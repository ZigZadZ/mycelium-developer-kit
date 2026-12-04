# Mycelium Contract Check

Review proposed changes to a recurring CSV or JSON import before promoting a supplier contract. This offline CLI compares two flat Data Refinery specifications and produces a deterministic JSON report with normalized contract hashes, changed columns, processing changes and review reasons. It reads contract metadata only.

```sh
python3 contract_check.py examples/before.json examples/after.json
python3 -m unittest -v test_contract_check
```

The first command prints the example report and exits 2 because the proposed contract requires review. Exit 0 means equivalent supported contract settings, and exit 1 means an unreadable or invalid contract. Use the status as a CI approval gate. Use Data Refinery or your existing validator on a rights-cleared fixture after review. An unchanged contract gives no assurance about actual feed contents or parser changes.

Each JSON input is capped at 32 KiB and 100 flat fields. Types are string, integer, number and boolean. The schema maps columns to types. The required_fields array lists required columns. Options default to false and support trim_strings, normalize_unicode and remove_duplicates. Column types, required fields, header membership and option changes are shown separately. Exact CSV headers make even optional column additions consequential. JSON Schema references, nested data, coercion equivalence, and runtime data checks are outside this interface. Reports include field names, so classify output as you would the input schema. Reports and hashes are reproducibility aids.

The CLI needs Python 3.10 or later and uses its standard library.
