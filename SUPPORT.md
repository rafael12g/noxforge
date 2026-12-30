# Support matrix / Compatibilité

**Protocol tests only.** Each preset targets an already running trusted server on IPv4 loopback. No engine is installed, started or tuned automatically. No API keys, remote URLs, streaming or cloud fallback. A local server can forward requests. Check its configuration before sending a document.

| Profile | Suggested port | List + text chat + UTF-8 | Thread benchmark | API reference |
|---|---:|---|---|---|
| ollama (default) | 11434 | Native API | Yes, requested threads | [Ollama](https://docs.ollama.com/api/) |
| llama.cpp | 8080 | Local v1 | Planned via llama-bench | [llama-server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) |
| lmstudio | 1234 | Local v1 | No | [LM Studio](https://lmstudio.ai/docs/developer/openai-compat) |
| vllm | 8000 | Local v1 | No | [vLLM](https://docs.vllm.ai/en/latest/serving/openai_compatible_server/) |

## Try a server / Essayer un moteur

Start with one command pair. Replace MODEL_ID with an exact chat ID returned by the first command. Use quotes around IDs with spaces. On Windows replace python with py if needed. Use the same port for both commands.

```sh
python noxforge.py models --engine llama.cpp
python noxforge.py chat MODEL_ID --engine llama.cpp --file README.fr.md

python noxforge.py models --engine lmstudio
python noxforge.py chat MODEL_ID --engine lmstudio

python noxforge.py models --engine vllm --port 8000
python noxforge.py chat MODEL_ID --engine vllm --port 8000
```

All three v1 presets share one adapter. It expects GET /v1/models returning data[].id and POST /v1/chat/completions returning choices[0].message.content as text. It cannot inspect server-side offload. An embedding model may be listed but cannot chat. Presets do not imply that every runtime supports every OS.

## Troubleshooting / Dépannage

| Symptom | First check |
|---|---|
| Connection refused / connexion refusée | Start the matching server and compare its port with the table. Use --port only for v1. |
| 401 or 403 | Authentication is unsupported. Keep existing access controls enabled. |
| 404 | Verify the selected API and port. Use the native profile for Ollama. |
| Missing model | Repeat models with identical flags. Check local weights, model ID and chat template. Cloud-labelled IDs are filtered. |
| File rejected | Use a regular UTF-8 file up to 16 KiB. No PDF, image or binary support yet. |
| Out of memory | Stop other workloads, try smaller weights or reduce server context. Check RAM and VRAM separately. |
| Same tok/s at every thread count | Check GPU offload and whether the runtime honors the thread count. Compare raw samples. |
| Export fails | Choose a new writable filename. Existing reports are never overwritten. |

## Hardware test priorities / Matériel à tester

| Target | First comparison | Evidence needed |
|---|---|---|
| Intel Arc A530M 4 GB + 24 GB RAM | CPU baseline vs Vulkan then SYCL if available | Driver, layers, peak memory and sustained throughput |
| NVIDIA GTX 1660 Ti + 16 GB RAM | CPU vs CUDA partial offload | Same GGUF, context and thermal state |
| CPU server with 96 GB RAM | 27–32B Q4, 2K context, thread sweep | CPU, channels, memory bandwidth and latency |
| AMD GPUs | Vulkan vs ROCm where supported | Card, runtime build, OS and driver |
| Apple Silicon | CPU vs Metal | Unified memory and power mode |
| ARM64 / low-memory CPU | Small model, short context | Architecture, footprint and cold start |

These are experiments, not measured results. CPU and GPU settings are controlled by the engine. Client CI uses simulated HTTP on Windows, Linux and macOS.

Future adapters under review include MLX, ONNX Runtime, OpenVINO, Transformers, ComfyUI and whisper.cpp. Colibri, Magnitude and Extensa need authoritative project links, API contracts and license checks first.

[Report a bug or hardware result](https://github.com/rafael12g/noxforge/issues/new/choose) · [Private concerns](SECURITY.md)

## Offline commands / Sans serveur

| Command | If it fails / En cas d’erreur |
|---|---|
| `python noxforge.py demo` | Keep both example JSON files alongside the checkout in examples/. Vérifie que le dossier examples est présent. |
| `python noxforge.py summary run.json` | Select a Protocol 1 file from bench. Utilise le fichier JSON original. |
| `python noxforge.py compare forward.json reverse.json` | Match versions, settings and sample counts. Inverse exactement l’ordre des threads au second passage. |
| `python noxforge.py import-llama llama-bench.json` | Use the output of `llama-bench -o json` with the fields of build b13678. Un fichier par exécution, sans mélanger les modèles. |
| `python noxforge.py catalog vision` | Keep MODELS.md next to the script. Les résultats décrivent les modèles envisagés. |

A comparison marked **inconclusive** is a valid result. Repeat with stable power and cooling, then report both outcomes. Un classement instable mérite aussi un retour.

For help, [open an issue](https://github.com/rafael12g/noxforge/issues/new/choose) with your OS, Python version, exact command and sanitized error. Questions in French are welcome. [Bench protocol](BENCHMARKS.md) · [Roadmap](ROADMAP.md)

## System and Saved / Matériel et conversations

Run `python noxforge.py doctor` or open System. Windows uses local PowerShell CIM queries. Linux reads system counters and uses lspci when present. macOS uses sysctl and system_profiler. Unknown fields can mean a utility is missing. Total system memory is neither free memory nor dedicated VRAM. A listed adapter is not proof of GPU acceleration.

In Chat, finish a turn and select Save locally. Confirm only if the conversation and files can be stored in plain text. Open Saved → Resume copy to continue. Changes require a new save. Close chat affects only the open session. Delete saved copy affects only the selected snapshot.

Sous Windows, le fichier SQLite se trouve dans `%USERPROFILE%\\.noxforge\\chats.sqlite3`. La sauvegarde reste sur le PC même si le logiciel est lancé depuis un SSD externe. Chaque sauvegarde crée une copie indépendante. Aucun enregistrement automatique.
