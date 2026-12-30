# Protocol 1 · Does the lead survive a reverse pass?

[Quick start](README.md) · [Guide en français](README.fr.md) · [Hardware report](https://github.com/rafael12g/noxforge/issues/new?template=hardware.md)

## Run a paired experiment

1. Pick one installed Ollama text model. Record the exact tag, artifact digest and quantization privately. Choose counts appropriate to your CPU.
2. Keep the same host, power profile, driver, runtime, cooling, backend and GPU offload. Close other inference clients. Note background work, throttling or a change of power source.
3. Run the two commands below in sequence with fresh filenames. Replace MODEL_ID. With five measured samples and three settings, this makes **36 requests** including six warm-ups.
4. Compare the files locally. Review the printed table, then share it with enough context to reproduce the experiment. Keep raw reports private.

```sh
python noxforge.py bench MODEL_ID --threads 2 4 8 --runs 5 --out forward.json
python noxforge.py bench MODEL_ID --threads 8 4 2 --runs 5 --out reverse.json
python noxforge.py compare forward.json reverse.json
```

For a single file, `python noxforge.py summary forward.json` prints the recorded median, thread and sample counts. It tolerates missing measurements. To see the spread in each setting, use `python noxforge.py summary forward.json --ranges`. The extra **Min tok/s** and **Max tok/s** columns show the smallest and largest recorded generation rates to two decimals. Both are `n/a` if the sample list is missing, empty or contains any invalid rate (not a positive finite number). If a recorded median lies outside the unrounded range, a warning on stderr names the row; the table still shows the recorded values and the exit status stays 0. The default table is unchanged. Neither summary prints model or host identifiers, accesses the server or modifies the report. Use `compare` for the stricter checks; the summary does not verify reported speeds against raw counters.

## Read the table

| Column | Meaning |
|---|---|
| Threads | Requested value of num_thread. The runtime may ignore it, especially with GPU offload. |
| Forward / Reverse | Median of individual generation rates for that setting in each pass |
| Change | 100 × (reverse / forward − 1). Negative means slower on the second pass at that same setting. |

The result is a conservative screening rule. In each pass the highest-median profile must have **every** measured rate above **every** rival rate. The same profile must lead both passes. A touch, overlap or reversal yields an inconclusive result. No statistical confidence level is implied. Reversing the order can reveal sensitivity to conditions but cannot isolate temperature, caching or other causes.

For example, the [synthetic forward sweep](examples/forward.json) and [reverse sweep](examples/reverse.json) both favor four threads. Run `python noxforge.py demo` to reproduce the README. Never submit these files as hardware evidence.

### Why can the fastest median still be inconclusive?

**Synthetic example.** Suppose the first four-thread sample in the forward sweep drops from 15 to 13 tok/s. Leave the reverse sweep unchanged.

| Requested threads | Forward samples (tok/s) | Median (tok/s) |
| ---: | --- | ---: |
| 4 | 13, 16, 17 | 16 |
| 8 | 12, 13, 14 | 13 |

Four threads still lead by median in both passes. But the slowest four-thread sample (13) falls below the fastest eight-thread sample (14). That overlap in one pass is enough for `compare` to report **Inconclusive**.

Repeat both passes in opposite orders with the same model, runtime, prompt, options and sample count. Keep the power mode fixed and close background jobs.

## What gets measured

One warm-up per requested thread count is excluded. Each request starts a new conversation asking for 50 common network protocols. The prompt, seed 42, temperature 0, context 2048 and generation cap 128 are fixed in the CLI. The runtime may reuse prompt cache or stop early. Generation speed is generated tokens × 1,000,000,000 / evaluation nanoseconds. Wall time includes prompt processing and request overhead. This protocol measures neither accuracy nor time to first token.

Only the native Ollama profile currently exposes the required counters here. A chat API returning text alone cannot supply equivalent measurements.

## Import llama-bench results

`llama-bench` from llama.cpp measures without a server and is not part of Protocol 1. Save its JSON, then print it as Markdown offline. The [synthetic example](examples/llama-bench.json) needs no model:

```sh
llama-bench -m model.gguf -t 4,8 -o json > llama-bench.json
python noxforge.py import-llama llama-bench.json
python noxforge.py import-llama examples/llama-bench.json
```

In the folder of the portable Windows ZIP, use its own Python: `runtime\python.exe noxforge.py import-llama examples\llama-bench.json`.

The report has one table for prompt processing and one for token generation, with the median, minimum and maximum tokens per second worked out from `samples_ns`. Above them stand the model type and size, the backends and the llama.cpp build. The CPU, GPU and device names, the file name, the CPU mask, the tensor overrides and the time of the test are not printed.

- The fields are those of build b13678 ([source](https://github.com/ggml-org/llama.cpp/blob/8fc66207115f6d567061819b19b01c632b1d4de9/tools/llama-bench/llama-bench.cpp#L1569)). A file of another build works if it has the same fields.
- A combined `-pg` row has one rate for both phases, so it is skipped. A note on stderr says how many were.
- Every row is checked first, skipped ones too. A missing, unknown or invalid field, or a speed that disagrees with `samples_ns`, stops the import with an error and no table. So does a file with only `-pg` rows.
- Apart from the columns shown, all rows need the same settings, model, build and machine. For a sweep of another setting, such as `-fa 0,1`, save one file per value.

## What gets checked

- Both inputs must have protocol 1, equal digest, runtime, prompt, options, OS family, architecture and logical CPU count.
- Use at least two distinct thread counts in exactly opposite orders. Keep the same number of measured samples everywhere, at least three. Use five or more for a community submission.
- Speeds and medians are recomputed from positive integer token and duration counters. Inconsistent values stop comparison before a table is printed.
- Same metadata cannot establish the same physical host, cooling, power mode, quantization provenance, actual offload or driver. Confirm these yourself. The tool does not verify report authenticity.

## Publish only what you choose

Raw reports contain model identifiers, a digest, runtime and platform details, the benchmark prompt, options and samples. The comparison prints aggregate measurements and a verdict only. Do not post private names, machine serials, logs, weights or conversations. Mark unknown settings as unknown. Compare different quantizations or models in separate experiments.

[Hardware targets](SUPPORT.md) · [What comes next](ROADMAP.md)
