"""Import llama-bench JSON as a Markdown report, separate from Protocol 1.

Fields and formats: test::get_fields and json_printer of llama.cpp b13678,
https://github.com/ggml-org/llama.cpp/blob/8fc66207115f6d567061819b19b01c632b1d4de9/tools/llama-bench/llama-bench.cpp#L1569
"""
import math
import re
import statistics
import sys

TEXT, FLAG, COUNT, SIZE, SIGNED, RATE = "text", "true or false", "a positive integer", "an integer from 0", "an integer", "a number from 0"
FIELDS = {
    "build_commit": TEXT, "build_number": SIZE, "cpu_info": TEXT, "gpu_info": TEXT, "backends": TEXT,
    "model_filename": TEXT, "model_type": TEXT, "model_size": COUNT, "model_n_params": COUNT,
    "n_batch": COUNT, "n_ubatch": COUNT, "n_threads": COUNT, "cpu_mask": TEXT, "cpu_strict": FLAG,
    "poll": SIZE, "type_k": TEXT, "type_v": TEXT, "n_gpu_layers": SIGNED, "n_cpu_moe": SIZE,
    "split_mode": TEXT, "main_gpu": SIZE, "no_kv_offload": FLAG, "flash_attn": SIGNED, "devices": TEXT,
    "tensor_split": TEXT, "tensor_buft_overrides": TEXT, "load_mode": TEXT, "lazy_mode": TEXT,
    "embeddings": FLAG, "no_op_offload": SIZE, "no_host": FLAG, "repack": FLAG, "fit_target": SIZE,
    "fit_min_ctx": SIZE, "n_prompt": SIZE, "n_gen": SIZE, "n_depth": SIZE, "test_time": TEXT,
    "avg_ns": COUNT, "stddev_ns": SIZE, "avg_ts": RATE, "stddev_ts": RATE,
}
SHOWN = ("model_type", "backends", "build_commit")
COLUMNS = ("n_prompt", "n_gen", "n_depth", "n_threads", "n_gpu_layers", "n_batch", "n_ubatch", "type_k", "type_v")
MEASURED = ("test_time", "avg_ns", "stddev_ns", "avg_ts", "stddev_ts")


def _valid(value, kind):
    if kind == TEXT:
        return isinstance(value, str)
    if kind == FLAG:
        return type(value) is bool
    if kind == RATE:
        return type(value) in (int, float) and 0 <= value <= sys.float_info.max
    low = {COUNT: 1, SIZE: 0, SIGNED: -2**31}[kind]
    return type(value) is int and low <= value < 2**64


def _rates(number, row):
    """Check one row and work out its speeds from the durations."""
    if not isinstance(row, dict):
        raise ValueError(f"Row {number} is not a llama-bench test.")
    expected = {*FIELDS, "samples_ns", "samples_ts"}
    build = "Expected llama-bench JSON as build b13678 writes it."
    lacks, unknown = expected - row.keys(), row.keys() - expected
    if lacks:
        raise ValueError(f"Row {number} lacks fields: {', '.join(map(repr, sorted(lacks)))}. {build}")
    if unknown:
        # An unknown name comes from the file and may be private, so only their number is told.
        raise ValueError(f"Row {number} has {len(unknown)} unknown field{'s' * (len(unknown) > 1)}. {build}")
    for name, kind in FIELDS.items():
        if not _valid(row[name], kind):
            raise ValueError(f"Row {number}: {name} is not {kind}.")
    for name in SHOWN:
        text = row[name]
        if not text.strip() or not (text.isascii() and text.isprintable()) or set(text) & set("`|"):
            raise ValueError(f"Row {number}: {name} cannot be shown in a Markdown table.")
    for name in ("type_k", "type_v"):
        if not re.fullmatch(r"\w+", row[name], re.ASCII):
            raise ValueError(f"Row {number}: {name} is not a plain type name such as f16 or q8_0.")
    tokens = row["n_prompt"] + row["n_gen"]
    if not tokens:
        raise ValueError(f"Row {number} has neither prompt nor generated tokens.")
    times, speeds = row["samples_ns"], row["samples_ts"]
    if not isinstance(times, list) or not times or not all(_valid(ns, COUNT) for ns in times):
        raise ValueError(f"Row {number}: samples_ns is not a list of positive integers.")
    rates = [tokens * 1e9 / ns for ns in times]
    # llama-bench writes samples_ts with six significant digits and avg_ts with six decimals.
    if (not isinstance(speeds, list) or len(speeds) != len(rates)
            or not all(_valid(ts, RATE) and math.isclose(ts, rate, rel_tol=1e-5)
                       for ts, rate in zip(speeds, rates))
            or not math.isclose(row["avg_ts"], statistics.fmean(rates), abs_tol=1e-6)):
        raise ValueError(f"Row {number}: the reported speeds disagree with samples_ns.")
    return rates


def _table(title, tokens, tests):
    print(f"\n### {title}\n")
    print(f"| {tokens} | Context depth (tokens) | Threads | GPU layers requested | Batch / micro-batch (tokens) "
          "| KV cache types | Samples | Median tok/s | Min tok/s | Max tok/s |")
    print("|" + " ---: |" * 5 + " --- |" + " ---: |" * 4)
    for row, rates in tests:
        layers = "default" if row["n_gpu_layers"] == -1 else row["n_gpu_layers"]
        print(f"| {row['n_prompt'] or row['n_gen']} | {row['n_depth']} | {row['n_threads']} | {layers} "
              f"| {row['n_batch']} / {row['n_ubatch']} | {row['type_k']} / {row['type_v']} | {len(rates)} "
              f"| {statistics.median(rates):.2f} | {min(rates):.2f} | {max(rates):.2f} |")


def report(rows):
    """Print the tables after checking every row; nothing is printed for a file with a bad row."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected the JSON list that llama-bench -o json writes.")
    tests = [(row, _rates(number, row)) for number, row in enumerate(rows, 1)]
    first, seen = rows[0], {}
    for number, row in enumerate(rows, 1):
        for name in FIELDS:
            if name not in COLUMNS + MEASURED and row[name] != first[name]:
                raise ValueError(f"Rows 1 and {number} differ in {name}, which the tables cannot show. "
                                 "Import one run at a time.")
        if row["n_prompt"] and row["n_gen"]:
            continue
        same = seen.setdefault(tuple(row[name] for name in COLUMNS), number)
        if same != number:
            raise ValueError(f"Rows {same} and {number} have the same settings.")
    prompt = [test for test in tests if not test[0]["n_gen"]]
    generation = [test for test in tests if not test[0]["n_prompt"]]
    skipped = len(tests) - len(prompt) - len(generation)
    if skipped == len(tests):
        raise ValueError("Only combined -pg rows found. One rate for both phases cannot be split.")

    print("llama-bench report, separate from Protocol 1\n")
    print(f"- Model: `{first['model_type']}`, {first['model_size'] / 2**30:.2f} GiB")
    print(f"- Backends: `{first['backends']}`")
    print(f"- llama.cpp build: {first['build_number']} (`{first['build_commit']}`)")
    if prompt:
        _table("Prompt processing", "Prompt tokens", prompt)
    if generation:
        _table("Token generation", "Generated tokens", generation)
    if skipped:
        print(f"Skipped {skipped} combined -pg row{'s' * (skipped > 1)}: "
              "one rate for both phases cannot be split.", file=sys.stderr)
