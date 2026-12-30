# NoxForge · A portable library for local AI

**Keep your models on one SSD. Choose where to run them.** Move between computers without downloading the weights again. With a compatible llama.cpp server, launch a GGUF from the drive and chat locally.

[Watch the 18-second overview · simulated data](https://rafael12g.github.io/noxforge/NoxForge-SSD.mp4)

**[Which GGUFs fit your PC?](https://rafael12g.github.io/noxforge/?lang=en)** Compare five example sizes before downloading a model, or select standalone GGUFs from your SSD. The browser uses names and sizes locally. Share a single estimate without filenames.

**[Windows x64 preview ZIP](https://github.com/rafael12g/noxforge/releases/download/v0.2.4-preview.1/NoxForge-Windows-x64.zip)** · **[Try Drive Check in your browser](https://rafael12g.github.io/noxforge/?lang=en)** · **[Download source ZIP](https://github.com/rafael12g/noxforge/archive/refs/heads/main.zip)** · Development build · [SSD guide](PORTABLE.md) · [Français](README.fr.md) · [Roadmap](ROADMAP.md)

**[Contribute without a GPU](https://github.com/rafael12g/noxforge/issues/19)** · [Verify a copy with SHA-256](https://github.com/rafael12g/noxforge/issues/20) · [★ Star NoxForge on GitHub](https://github.com/rafael12g/noxforge)

[![Simulated transfer · compare the two drives](media/drive-check.svg)](https://rafael12g.github.io/noxforge/?lang=en)

Index eight formats including GGUF, Safetensors and ONNX on an external SSD. Compare paths and sizes offline, then chat with a GGUF using llama.cpp. The ZIP includes the [offline demo](docs/index.html).

![NoxForge model library displaying the built-in illustrative collection](media/library.png)

### Try it without a GPU or model

1. **[Windows x64 preview ZIP](https://github.com/rafael12g/noxforge/releases/download/v0.2.4-preview.1/NoxForge-Windows-x64.zip)** · Extract once onto your SSD. Python is bundled. Models and engines are separate. [SHA-256 checksum](https://github.com/rafael12g/noxforge/releases/download/v0.2.4-preview.1/NoxForge-Windows-x64.zip.sha256). The source ZIP requires Python 3.10+.
2. Open **Start-SSD.cmd** on Windows or run `python3 gui.py --portable` on macOS and Linux.
3. Select **Try demo → Simulate drive move**. Spot one missing file, one size change and one addition in a fictional six-file library.

**Library** shows files. **Models** lists IDs served by an already running local engine. Use **Launch & chat** for a trusted standalone GGUF. **Save locally** offers an encrypted snapshot by default or a faster plaintext copy in Workspace in portable mode. Encryption slows saving and unlocking only. Keep the passphrase safe. JSON exports and previous plaintext copies remain readable. Standard launch keeps the original home-folder location.

### Run a model from the drive

**Windows x64** · Open **Start-SSD.cmd → Library → Run from SSD**. Pick CPU, Vulkan or CUDA 12.4 and click **Prepare runtime**. Check the confirmation before downloading. The [verified archives](PORTABLE.md#runtime-manager) stay on your drive for offline reuse. Preparing a runtime does not launch a server.

### Model Hub · check a model before downloading

1. Open **Library → Model Hub**, search public Hugging Face repositories and choose Chat or Code as the SSD destination.
2. Choose a publisher, click **List files**, then filter by quantization (e.g. Q4_K_M) or size in GiB. AutoFit estimates memory needs before transfer.
3. Check the source and license in **Model card**, then click **Review download**. Repeat with the same file to resume after interruption.

Search terms go to Hugging Face. Only standalone root GGUFs with size and SHA-256 are listed. The digest verifies the transfer. It does not establish trust in the publisher. Downloads never launch a model.

**Manual setup on any platform** · From the extracted folder, point NoxForge at a trusted [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) server. Replace the example path.

```sh
python3 gui.py --portable --llama-server /path/to/llama-server
```

In **Library**, choose **Get Qwen2.5 0.5B** and review the 491 MB download, or select a standalone GGUF already in Models. Click **Launch & chat**. To switch, return to **Library → Stop SSD server**. [Windows, resume and limitations](PORTABLE.md#gguf) · [Real CPU test](https://github.com/rafael12g/noxforge/actions/runs/51801755194)

### Check your own copy

1. Put your models in `Models/`, select **Rescan**, then **↓ Inventory**. Keep the JSON private. It contains relative filenames.
2. Open NoxForge on the destination computer, select **Rescan → Compare inventory** and choose the original JSON.
3. Review differences before removing the originals. Filters are ignored. Renames appear as a missing file and an addition. Equal sizes do not prove equal contents.
4. Open **Share test results** after a real comparison. Preview the counts and download the TXT locally. It excludes filenames, paths, hardware details and chat data. A skipped file makes the scan incomplete. Nothing is posted automatically.

**[Share your drive test in #11](https://github.com/rafael12g/noxforge/issues/11)** · Include your OS, drive type and counts. Keep paths and JSON private. If this helped you catch a missing file, consider starring NoxForge.

<p align="center">
<a href="https://github.com/rafael12g/noxforge/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/rafael12g/noxforge?style=flat-square&amp;color=9dffe2"></a>
<a href="https://github.com/rafael12g/noxforge/forks"><img alt="Forks" src="https://img.shields.io/github/forks/rafael12g/noxforge?style=flat-square&amp;color=b6adff"></a>
<a href="https://github.com/rafael12g/noxforge"><img alt="Star NoxForge" src="https://img.shields.io/badge/%E2%98%85-Star%20NoxForge-9dffe2?style=for-the-badge"></a>
</p>


<p align="center">
  <a href="https://github.com/rafael12g/noxforge/actions/workflows/tests.yml"><img alt="CLI tests" src="https://github.com/rafael12g/noxforge/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="LICENSE"><img alt="Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-9dffe2?style=flat-square"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-b6adff?style=flat-square">
</p>

<p align="center">
  <b><a href="README.fr.md">Français</a> · <a href="ROADMAP.md">Roadmap</a> · <a href="MODELS.md">Model atlas</a> · <a href="SUPPORT.md">Engine support</a> · <a href="CONTRIBUTING.md">Contribute</a></b>
</p>

### How much RAM is available on this computer?

Rescan in **Library** to refresh available and total system RAM on Windows and Linux. macOS reports total RAM only. Missing readings show as `unknown`. These values stay out of exported inventories.

On Windows, each hardware adapter reported by DXGI shows dedicated video memory and shared system memory separately. Linux shows VRAM where the driver exposes `mem_info_vram_total`. Unsupported readings, including macOS, stay unknown. Shared memory uses system RAM. Do not add it to VRAM. Capacities do not predict free memory or model fit.

### Choose a GGUF with AutoFit

**Model guide** uses filenames and folders to suggest chat, code, reasoning or lightweight GGUF files. It prefers the largest estimated RAM fit, then a hybrid trial. Lightweight picks the smallest eligible candidate. The second suggestion uses only the filtered repository you listed, excluding occupied targets and files larger than free disk space. Prepare search fills a sample query locally. Search contacts Hugging Face. Review the publisher, license and model card before downloading.

**Run from SSD** ranks local files only. **Model Hub** estimates memory before download. After a scan, it checks the exact target path and size only. Renamed or moved files can appear absent. Select a matching local file to request a full publisher SHA-256 check at launch. A size conflict blocks the download. Selecting a file never starts a model or installs a runtime.

In **Library → Run from SSD**, click **Select largest in RAM budget** to select the largest file within the estimated RAM budget. You can also choose any listed file to see its margin. **Launch & chat** remains a separate action.

For the launcher's 2,048-token context, AutoFit compares available RAM against file size plus the greater of 2 GiB and 20% of file size. With 8 GiB available, a 5 GiB GGUF leaves an estimated 1 GiB margin. Actual cache and runtime requirements vary by architecture. File size predicts neither quality nor compatibility. If available RAM is unknown, selection stays manual.

**Select largest hybrid candidate** suggests a CPU + GPU trial when a file exceeds the RAM-only budget. For an 18 GiB file with 16 GiB available RAM, this heuristic requires moving about 5.6 GiB of weights to the GPU. An 8 GiB card contributes at most 6.4 GiB to this estimate. Free VRAM is unknown. Shared memory and multiple cards are never added together.

[Runtime Manager](PORTABLE.md#runtime-manager) lets you choose a verified package or a startup-approved llama.cpp build and GPU layer count.

## Optional CLI benchmark · four threads or eight?

NoxForge is a free Python toolkit for local AI. Run a model with several thread counts, reverse the order and find out whether the same setting still leads. Turn the result into a Markdown table you can share without publishing your raw report.

**Browser and CLI preview** · Standard library only · No account · No automatic uploads

**[Previous 0.2.3 release without Drive check](https://github.com/rafael12g/noxforge/releases/tag/v0.2.3)** · [GIF](media/demo.gif)

### Run the synthetic benchmark

With Git and Python 3.10 or later, run the following. Substitute `py` on Windows or `python3` on Linux and macOS if needed.

```sh
git clone https://github.com/rafael12g/noxforge.git
cd noxforge
python noxforge.py demo
```

![NoxForge CLI · demo](media/demo.gif)

**Synthetic example** · Three samples per setting and pass. Values are median generated tokens per second.

| Threads | Forward | Reverse | Change |
| ---: | ---: | ---: | ---: |
| 2 | 10.00 | 9.00 | -10.0% |
| 4 | 16.00 | 15.00 | -6.2% |
| 8 | 13.00 | 12.00 | -7.7% |

In this example every setting slowed down on the second pass. Four threads still led both times. If the leader changes or its sample range overlaps a rival's in either pass, NoxForge calls the comparison **inconclusive**. [Inspect the two inputs](examples) · [Read the method](BENCHMARKS.md)

## Run it on your machine

**[Real CPU run](results/README.md)** · Qwen2.5 0.5B Q4_K_M on a hosted AMD EPYC VM reached 57.57 and 57.82 tok/s with two requested threads. Both raw sweeps are available.

Start [Ollama](https://ollama.com/) with a local text model. Run `python noxforge.py models` first. Replace `MODEL_ID` with an exact name from the list. Choose thread counts suitable for your CPU and keep the machine on the same power profile.

```sh
python noxforge.py bench MODEL_ID --threads 2 4 8 --runs 5 --out forward.json
python noxforge.py bench MODEL_ID --threads 8 4 2 --runs 5 --out reverse.json
python noxforge.py compare forward.json reverse.json
```

Only have one report? Run `python noxforge.py summary forward.json`. Add `--ranges` to include the minimum and maximum recorded generation rates and to be warned about a median outside them. Both report commands work offline. The benchmark requests thread counts, and the engine may ignore them. No permanent settings change.

Already use `llama-bench`? Save its output with `-o json`, then run `python noxforge.py import-llama llama-bench.json` for separate prompt processing and token generation tables. [Supported format and limits](BENCHMARKS.md#import-llama-bench-results)

**[Join the first hardware experiment →](https://github.com/rafael12g/noxforge/issues/2)** A clear lead, a tie and a slowdown all help. Include your backend and GPU offload if known. Review the table before posting. Keep your raw files private.

## Chat with a local model

| Running server | Find model IDs | Text + one file | Benchmark |
|---|---|---|---|
| Ollama | `python noxforge.py models` | Native | Thread sweep |
| llama.cpp | `python noxforge.py models --engine llama.cpp` | Local v1 | Planned |
| LM Studio | `python noxforge.py models --engine lmstudio` | Local v1 | Unavailable |
| vLLM | `python noxforge.py models --engine vllm` | Local v1 | Unavailable |

```sh
python noxforge.py chat MODEL_ID --engine llama.cpp --file README.md
```

Try asking “Which features can I use without a model?” Omit the file for a plain chat. Type `/quit` to leave. The file must be UTF-8 text up to 16 KiB. Chat history stays in client memory and is resent on each turn. The local server can log or forward requests. [Privacy and security](SECURITY.md)

These are four connection profiles across two API formats. CI exercises simulated responses. [Check real-world validation status and troubleshoot](SUPPORT.md).

## Where this is going

| Horizon | What you will be able to do |
|---|---|
| **Now** | Portable inventory, chat, search the [30-category atlas](MODELS.md), measure Ollama and compare two sweeps |
| **Next** | Expand the verified catalog and detect compatible local engines |
| **Then** | Compare CPU/GPU configurations, choose a profile in a desktop chat and inspect PDFs and screenshots |
| **Long term** | Search offline references on the SSD, exchange opt-in hardware profiles and route tasks to specialist tools |

[Milestones and acceptance tests](ROADMAP.md) · [Design decisions](DESIGN.md) · [Change log](CHANGELOG.md)

## Help build the evidence

- **No GPU?** Try the demo and tell us where the [first run](SUPPORT.md) was confusing.
- **Have a laptop?** [Submit a hardware report](https://github.com/rafael12g/noxforge/issues/new?template=hardware.md). Unusual or older hardware is welcome.
- **Write Python?** Run `python -m unittest -v` and pick a [starter issue](https://github.com/rafael12g/noxforge/labels/good%20first%20issue). English and French welcome.

[Contribution guide](CONTRIBUTING.md) · [Community guidelines](CODE_OF_CONDUCT.md) · [Support](SUPPORT.md) · [Apache 2.0](LICENSE)

NoxForge distributes code and synthetic examples. Models, engines and datasets have their own licenses.

## Contributors

If this helps you, click **Star** at the top of the repository.

<a href="https://github.com/rafael12g"><img src="https://github.com/rafael12g.png?size=80" width="56" alt="rafael12g"></a>
<a href="https://github.com/zakehowell"><img src="https://github.com/zakehowell.png?size=80" width="56" alt="zakehowell"></a>
<a href="https://github.com/bhumika-231206"><img src="https://github.com/bhumika-231206.png?size=80" width="56" alt="bhumika-231206"></a>
<a href="https://github.com/faizmd26"><img src="https://github.com/faizmd26.png?size=80" width="56" alt="faizmd26"></a>

[rafael12g](https://github.com/rafael12g/noxforge/pull/16) · [zakehowell](https://github.com/rafael12g/noxforge/pull/3) · [bhumika-231206](https://github.com/rafael12g/noxforge/pull/6) · [faizmd26](https://github.com/rafael12g/noxforge/pull/15)

Automated co-author · [factory-droid\[bot\]](https://github.com/rafael12g/noxforge/commit/f9da43c0c8473bae6529bbda92dac585d7441bc0)

[GitHub contributors](https://github.com/rafael12g/noxforge/graphs/contributors)
