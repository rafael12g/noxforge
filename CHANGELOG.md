# Change log

Changes on main are previews until a tag and release notes are published. [Roadmap](ROADMAP.md)

## Unreleased · Portable library

- Export local file selections and preview or copy to another drive with [Travel Pack](PORTABLE.md#travel-pack). Verify SHA-256 and preserve existing files.
- Browse Atlas by family, inspect nested bundles, plan catalog sizes and group complete split GGUF sets.
- Attach one image per turn with a compatible engine. Choose an optional llama.cpp projector. Image bytes stay out of saved chats and exports.
- Choose encrypted or plaintext snapshots and share drive comparison counts without filenames.

### SSD chat

- Download a single reviewed Qwen starter with resume, SHA-256 verification and no silent overwrite.
- Opt in to running a trusted llama-server from Library, chat and stop the managed child.

### Drive check

- Compare a private inventory JSON (up to 16 MiB) against the full scan in the browser. Review missing, resized and added paths, including warnings for skipped entries.
- Try a simulated drive move with no weights installed. Matching paths and lengths do not verify contents.

## 0.2.3 · Portable library

- Scan Models by relative path, inspect file sizes and filter eight formats.
- Keep manual chat snapshots beside the app with --portable.
- Try a clearly labeled sample collection offline.

## 0.2.2 · System checks and saved chats

- System and doctor show local CPU, RAM, graphics names and missing resources.
- Save a conversation manually, reopen a copy after a restart or remove it from SQLite.

## 0.2.1 · Streaming chat

- Stream Ollama and local v1 text into the browser. Stop discards the partial turn and keeps the draft.
- Switch between in-memory conversations, delete chats or export their contents as JSON.
- Send with Enter and insert a line with Shift+Enter.

## 0.2.0 · Local web interface

- Explore the measured reference and run paired Ollama benchmarks from the browser.
- Select a local model and chat with an optional UTF-8 file.
- Launch with Start.cmd or python gui.py. No extra runtime dependencies.

## 0.1.0 · Two-pass comparison

- Try `python noxforge.py demo` with bundled synthetic data. No model or server required.
- Compare matching Protocol 1 reports in reverse thread order. Validate counters, report changes and flag inconclusive runs.
- Read a single report with `summary`, contributed by [@zakehowell](https://github.com/zakehowell) in [#3](https://github.com/rafael12g/noxforge/pull/3).
- New English and French onboarding, a reproducibility guide and a design map.

Existing Protocol 1 exports still work with summary. Comparison requires two complete sweeps with the same settings, at least two profiles and at least three measured samples per profile. No report format migration is required.

## Initial CLI preview

- Ollama chat, optional UTF-8 attachment, thread sweeps and JSON export.
- Local v1 connection profiles for llama.cpp, LM Studio and vLLM.
- Searchable model planning catalog and cross-platform tests using simulated servers.
