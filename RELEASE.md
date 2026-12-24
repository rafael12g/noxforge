# NoxForge 0.1.0 · CLI preview

Download **noxforge-0.1.0.zip**, extract it and open the extracted folder in a terminal. Python 3.10+ is the only dependency for the offline demo. No installation script, weights or model server are bundled.

```sh
python noxforge.py demo
python noxforge.py catalog vision
python noxforge.py summary examples/forward.json
```

Use py on Windows or python3 on Linux and macOS if needed. SHA256SUMS covers the packaged ZIP.

This preview includes local text chat, one optional UTF-8 attachment, Ollama thread sweeps, Markdown summaries and two-pass comparisons. The demo uses synthetic fixtures. Live benchmarking requires a running Ollama server and an installed text model. The other server profiles expose chat only. No desktop GUI yet.

Thanks to [@zakehowell](https://github.com/zakehowell) for the offline summary in [#3](https://github.com/rafael12g/noxforge/pull/3).
