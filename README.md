# Mycelium developer kit

Use the [machine-readable discovery document](discovery.json) to select an integration. See [Evaluate Mycelium](EVALUATE.md) for the path from an offline check to a reviewed trial and repeat service.

Check a supplier's schema before import, validate and normalize a sample of records, or measure data quality without returning a transformed batch. Start with the synthetic examples. A private evaluation uses one scoped grant issued by ZigZadz Ventures LLC after a voluntary inquiry.

| Tool | Input | Result |
| --- | --- | --- |
| [Contract Check](contract-check/README.md) | Two flat data contracts | A machine-readable comparison of field, type, required-field and option changes |
| Data Refinery | Typed JSON records and a field contract | Normalized records, rejected-row details, counts and a receipt |
| Data Quality | Typed JSON records and a quality contract | Quality measurements, rule results and a receipt |

## Compare a supplier contract offline

Use Python 3.10 or later. From the repository root:

```sh
python3 contract-check/contract_check.py contract-check/examples/before.json contract-check/examples/after.json
```

The supplied change exits 2 and prints a report. Exit 0 means the supported contract fields match. Exit 1 indicates invalid input or a read error. Review the output before applying a schema change. The [example report](contract-check/examples/report.json) shows the expected diff.

## Install the SDK and verify both sample workflows

Use the download just reviewed against the publisher's release SHA-256. These commands require Python 3.10+, venv and pip and use the bundled wheel without accessing a package index.

```sh
python3 -m zipfile -e mycelium-public-sdk-1.0.2.zip sdk
python3 -m venv .venv
.venv/bin/python -m pip install --no-index --no-deps sdk/mycelium_public_sdk-1.0.2-py3-none-any.whl
.venv/bin/python sdk/examples/verify_samples.py
```

The SDK examples contain the request, response and verification receipt for each synthetic Refinery and Data Quality operation. The SDK v1.0.2 reads receipt versions 1 and 2. The wheel uses the Python standard library at runtime. The SDK ZIP includes its source and integration guide.

## Connect an MCP host over stdio

```sh
.venv/bin/python -m pip install --no-index --no-deps mycelium_public_mcp-1.0.3-py3-none-any.whl
.venv/bin/mycelium-public-mcp < mcp-stdio-example.jsonl
```

The example initializes and lists tools offline. MCP v1.0.3 uses the standard library and the bundled tool schemas. For an approved evaluation, configure your host with the absolute path to the installed command. Set the provisioned HTTPS DNS origin in `NECTAR_ORIGIN` and inject the grant through your host's secret store as `NECTAR_TOKEN`. Keep the credential out of shell history, logs and checked-in settings.

1. Find the service in [catalog.json](catalog.json) and read its private contract with `nectar_catalog`.
2. Use `nectar_assess` with the service ID, record count and canonical request byte count. Check the grant and service limits before submitting.
3. Explicitly confirm one authorized sample using `nectar_refine` or `nectar_data_quality`. The evaluation supports up to 100 records and 65,536 canonical JSON bytes, subject to the issued grant and service. Keep your request, result and receipt together.
4. Verify the receipt using the SDK. After a timeout or an invalid receipt, ask the operator to verify attempt status before submitting again. A lost response can still consume a grant. HTTP 401 calls for a credential or grant check, 413 calls for a smaller request, and 429 calls for checking the limit or waiting as instructed by the operator.

Start with synthetic rows. Use only data you are authorized to share under the evaluation agreement. The offline CLI and sample verification are available immediately. Ask about a scoped evaluation or a reviewed paid batch through the [ZigZadz business contact](https://zigzadz-ventures.pages.dev/contact). Include the format, approximate volume, required checks, expected frequency and handling requirements. Keep real data and credentials out of the initial message.

See [LICENSE](LICENSE) and [release scope](RELEASE_SCOPE.md).
