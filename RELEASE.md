# NoxForge 0.2.1 · Streaming chat

Download **noxforge-0.2.1.zip** below and extract the entire folder. Python 3.10+ and a browser are required. No pip dependencies or model download are needed to explore the recorded benchmark.

- **Windows** — double-click Start.cmd or run `py gui.py` from PowerShell.
- **macOS / Linux** — run `python3 gui.py` from the extracted directory.
- Keep the terminal open. If the browser does not open, use the private URL printed there. Stop the server with Ctrl+C.

The first chart shows a measured GitHub Actions reference. Start Ollama with an installed text model to run your own 1 vs 2 thread benchmark. Export both JSON reports before refreshing the page. Models and Chat also support local llama.cpp, LM Studio and vLLM servers on their default ports.

English browser interface. Session data stays in memory in the client. Your chosen engine receives the conversation and attachment and can log or forward requests. Replies stream progressively. Stop cancels the browser request and restores the draft. The engine may keep computing until it detects disconnection. Switch between chats in this tab, export a JSON copy or delete a conversation. Reloading clears all chats. Command-line tools remain available via `python noxforge.py --help`.

[Preview the dashboard](https://github.com/rafael12g/noxforge/blob/main/media/dashboard.png) · [Report an issue](https://github.com/rafael12g/noxforge/issues/new/choose)

[Live Ollama check](https://github.com/rafael12g/noxforge/actions/runs/51623720389) · [Browser interaction tests](https://github.com/rafael12g/noxforge/actions/runs/51623900416)
