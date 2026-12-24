# NoxForge

**[Download NoxForge 0.2.2 for Windows, Linux and macOS](https://github.com/rafael12g/noxforge/releases/download/v0.2.2/noxforge-0.2.2.zip)** · [Français](README.fr.md) · [Release notes](RELEASE.md)

Benchmark local AI in your browser. Compare generation speed across CPU settings, inspect every sample and chat with your own models.

![NoxForge benchmark lab showing the recorded CPU reference on GitHub Actions](media/dashboard.png)

**Get started** — Extract the complete ZIP with Python 3.10+ installed. Double-click **Start.cmd** on Windows or run `python3 gui.py` on macOS and Linux. Keep the terminal open. Stop with Ctrl+C.

Explore the reference without a model. Choose **Models** to connect to a running local engine or **New benchmark** to run 24 Ollama requests. **Export** saves both reports. Refreshing clears the current session.

**New in 0.2.2** — Open **System** or run `python noxforge.py doctor` for offline hardware checks. **Save locally** stores a copy including attachments in unencrypted SQLite. Open **Saved** to resume or remove it. Only saved copies survive refresh.

**Live chat** — Enter sends, Shift+Enter adds a line. Stop interrupts the reply and restores your draft. Switch, export or delete chats in this tab. JSON exports include attached text in plain text. Reloading clears the session.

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

## Are eight threads actually faster than four?

NoxForge is a free Python toolkit for local AI. Run a model with several thread counts, reverse the order and find out whether the same setting still leads. Turn the result into a Markdown table you can share without publishing your raw report.

**Browser and CLI preview** · Standard library only · No account · No automatic uploads

**[Download the preview](https://github.com/rafael12g/noxforge/releases/tag/v0.2.2)** · [GIF](media/demo.gif)

## Try it without a model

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

Only have one report? Run `python noxforge.py summary forward.json`. Both report commands work offline. The benchmark requests thread counts, and the engine may ignore them. No permanent settings change.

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
| **Now** | Chat, search the [30-category atlas](MODELS.md), measure Ollama and compare two sweeps |
| **Next** | Reproduce results on real engines, import llama-bench measurements and distinguish prompt speed from generation |
| **Then** | Compare CPU/GPU configurations, choose a profile in a desktop chat and inspect PDFs and screenshots |
| **Long term** | Carry models and searchable references on an SSD, exchange opt-in hardware profiles and route tasks to specialist tools |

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

[GitHub contributors](https://github.com/rafael12g/noxforge/graphs/contributors)
