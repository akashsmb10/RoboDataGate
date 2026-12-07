# Release format

Per episode SHA-256: ASCII `RDG1|{rows}x{cols}|{column names separated by |}|` followed by C-order little-endian float64 bytes. Builder normalizes signed zeros. CSV output uses 17 significant digits; verifier uses round-trip parsing. Optional Parquet storage uses the same logical hash.

Merkle leaves are episode content hashes in ascending episode-ID order. Hash concatenated binary children with SHA-256, duplicating the last child on odd levels. Empty tree hashes empty bytes. Root commits to ordered content, not all metadata.

`registry.json` and `config.json` are hashed as Python `json.dumps(obj, sort_keys=True, allow_nan=False).encode()`; config contains embodiment, thresholds and schema version. `manifest.json` records those digests, source note, release version, storage, accepted entries, exclusion reasons and Merkle root. IDs are restricted to letters, numbers, underscore and hyphen. Verifier checks expected paths, schema, data hashes, registry/config agreement, monotonic time, finite data and all nine quality statistics. It rejects unlisted files. Manifest is not signed; authenticity requires an external trust anchor.

Manifest paths always use forward slashes, including on Windows.
