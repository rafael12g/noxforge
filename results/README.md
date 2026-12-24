# CPU reference · Qwen2.5 0.5B

[Execution log](https://github.com/rafael12g/noxforge/actions/runs/51621298291) · [Workflow at measurement](https://github.com/rafael12g/noxforge/blob/84b6e4a536acf9b9e19770a555bb540feb740e91/.github/workflows/cpu.yml) · [Forward](forward.json) · [Reverse](reverse.json)

GitHub-hosted Linux x86-64 VM, 4 logical CPUs, host CPU reported as AMD EPYC 9V74. Ollama 0.40.25 reported 100% CPU, Q4_K_M and context 2048 for qwen2.5:0.5b. Protocol 1, one warm-up then five measured responses per setting in each pass. Generation medians in tok/s.

| Requested threads | Forward | Reverse | Change |
| ---: | ---: | ---: | ---: |
| 1 | 37.04 | 36.06 | -2.6% |
| 2 | 57.57 | 57.82 | +0.4% |

Two requested threads led both passes with disjoint sample ranges. This single virtual machine does not establish optimal settings on other hosts. Thread scheduling, physical cores, concurrent tenants, cooling and power settings were not independently observed. No GPU or answer-quality comparison was performed.

Verify from the repository root without a server.

```sh
python noxforge.py compare results/forward.json results/reverse.json
```

To repeat on another machine follow [Protocol 1](../BENCHMARKS.md) with thread counts 1 and 2. Compare the model digest before interpreting differences. The Ollama model tag can move.
