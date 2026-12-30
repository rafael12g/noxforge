"""NoxForge • local chat and thread benchmarks."""
import argparse
import http.client
import json
import math
import os
import platform
import statistics
import sys
import time
from pathlib import Path

PORT = 11434
SERVERS = {"llama.cpp": 8080, "lmstudio": 1234, "vllm": 8000}
PROMPT = "List 50 common network protocols and briefly explain each one."


def api(path, body=None):
    return request(PORT, "/api/" + path, body)


def bounded_json(stream, limit=16 * 1024 * 1024):
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("JSON exceeds the 16 MiB limit.")
    return json.loads(data)


def request(port, path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=300)
    try:
        conn.request("GET" if body is None else "POST", path,
                     None if body is None else json.dumps(body),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Local server HTTP {response.status} on {path}")
        result = bounded_json(response)
        if "error" in result:
            raise ValueError("Local server rejected the request")
        return result
    finally:
        conn.close()


def models():
    return {m["name"]: m for m in api("tags")["models"]
            if "cloud" not in m["name"].lower()}


def check(name):
    if name not in models():
        raise ValueError("Choose an installed model from 'models'.")
    info = api("show", {"model": name})
    if info.get("remote_host") or info.get("remote_model"):
        raise ValueError("Remote models are disabled.")


def attach(path):
    if not path.is_file():
        raise ValueError("Expected a regular UTF-8 file.")
    with path.open("rb") as f:
        data = f.read(16385)
    if len(data) > 16384 or b"\0" in data:
        raise ValueError("Use a UTF-8 text file up to 16 KiB.")
    return data.decode("utf-8")


def ask(name, history, message, options):
    messages = history + [{"role": "user", "content": message}]
    reply = api("chat", {"model": name, "stream": False,
                         "messages": messages, "options": options})
    if not reply.get("done"):
        raise ValueError("Incomplete response")
    return reply


def v1_models(port):
    rows = request(port, "/v1/models")["data"]
    return [row["id"] for row in rows if isinstance(row["id"], str)
            and row["id"].isprintable() and "cloud" not in row["id"].lower()]


def v1_answer(port, name, history, message):
    payload = {"model": name, "stream": False,
               "messages": history + [{"role": "user", "content": message}]}
    result = request(port, "/v1/chat/completions", payload)
    content = result["choices"][0]["message"]["content"]
    if not isinstance(content, str) or not content.strip():
        raise ValueError("The server returned no text.")
    return content


def catalog(query):
    rows = Path(__file__).with_name("MODELS.md").read_text(encoding="utf-8").splitlines()
    matches = [line for line in rows if line.startswith("| ") and query.casefold() in line.casefold()]
    print("Planning catalog only. Run models to list installed IDs.")
    print("\n".join(matches) or "No match.")


def chat(name, file, port=None):
    history = []
    prefix = "Document:\n" + attach(file) + "\nQuestion:\n" if file else ""
    print("New session. /quit to leave.")
    while True:
        line = input("you › ").strip()
        if line == "/quit":
            return
        if not line:
            continue
        message = prefix + line
        if port is None:
            answer = ask(name, history, message, {})["message"]["content"]
        else:
            answer = v1_answer(port, name, history, message)
        print(name, "›", "".join(c for c in answer if c.isprintable() or c in "\n\t"))
        history.extend([{"role": "user", "content": message},
                        {"role": "assistant", "content": answer}])
        prefix = ""


def bench(name, threads, runs):
    if runs < 1 or any(n < 1 for n in threads):
        raise ValueError("Threads and runs must be positive.")
    opts = dict(num_ctx=2048, num_predict=128, seed=42, temperature=0)
    report = dict(protocol=1, model=name, digest=models()[name]["digest"],
                  runtime=api("version")["version"], os=platform.system(),
                  arch=platform.machine(), logical_cpus=os.cpu_count(),
                  options=opts, prompt=PROMPT, profiles=[])
    for n in dict.fromkeys(threads):
        samples = []
        for i in range(runs + 1):
            start = time.perf_counter()
            result = ask(name, [], PROMPT, dict(opts, num_thread=n))
            elapsed = time.perf_counter() - start
            if i:
                count, duration = result["eval_count"], result["eval_duration"]
                if min(count, duration) <= 0:
                    raise ValueError("Invalid runtime counters")
                samples.append(dict(tokens=count, eval_ns=duration,
                                    seconds=elapsed, tps=count * 1e9 / duration))
        median = statistics.median(s["tps"] for s in samples)
        report["profiles"].append(dict(threads=n, median_tps=median, samples=samples))
        print(f"{n:3} threads   {median:7.2f} tok/s")
    best = max(report["profiles"], key=lambda p: p["median_tps"])
    print("Highest median generation rate:", best["threads"], "threads")
    return report


def _number(value):
    return type(value) in (float, int) and 0 < value <= sys.float_info.max


def _sweep(report):
    """Validate a full Protocol 1 sweep and reconstruct speeds from counters."""
    if (not isinstance(report, dict) or type(report.get("protocol")) is not int
            or report["protocol"] != 1):
        raise ValueError("Both inputs must be Protocol 1 reports.")
    required = ("digest", "runtime", "prompt", "os", "arch")
    if any(not isinstance(report.get(k), str) or not report[k].strip() for k in required):
        raise ValueError("Missing model, runtime, prompt or system metadata.")
    options = report.get("options")
    if (not isinstance(options, dict) or not all(
            type(options.get(k)) is int for k in ("num_ctx", "num_predict", "seed"))
            or options["num_ctx"] < 1 or options["num_predict"] < 1
            or type(options.get("temperature")) not in (int, float)
            or not 0 <= options["temperature"] <= sys.float_info.max
            or type(report.get("logical_cpus")) is not int or report["logical_cpus"] < 1):
        raise ValueError("Incomplete benchmark settings or CPU count.")
    rows = report.get("profiles")
    if not isinstance(rows, list) or len(rows) < 2:
        raise ValueError("Compare at least two thread counts.")
    rates = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid benchmark profile.")
        n = row.get("threads")
        samples = row.get("samples")
        if type(n) is not int or n < 1 or n in rates:
            raise ValueError("Thread counts must be distinct positive integers.")
        if not isinstance(samples, list) or len(samples) < 3:
            raise ValueError("Use at least three measured samples per setting.")
        rates[n] = []
        for sample in samples:
            if not isinstance(sample, dict):
                raise ValueError("Invalid sample.")
            tokens, ns = sample.get("tokens"), sample.get("eval_ns")
            if not all(type(v) is int and 0 < v < 2**63 for v in (tokens, ns)):
                raise ValueError("Missing or invalid generation counters.")
            rate = tokens * 1e9 / ns
            if not _number(sample.get("tps")) or not math.isclose(rate, sample["tps"]):
                raise ValueError("Sample speed disagrees with raw counters.")
            rates[n].append(rate)
        if not _number(row.get("median_tps")) or not math.isclose(
                statistics.median(rates[n]), row["median_tps"]):
            raise ValueError("Reported median disagrees with samples.")
    return rates


def compare(first, second):
    """Print a metadata-free Markdown comparison after validating both inputs."""
    a, b = _sweep(first), _sweep(second)
    for field in ("digest", "runtime", "prompt", "options", "os", "arch", "logical_cpus"):
        if first[field] != second[field]:
            raise ValueError(f"Different {field} values. Repeat under matching conditions.")
    if list(a) != list(reversed(b)):
        raise ValueError("Repeat the same thread counts in reverse order.")
    sizes = {len(values) for sweep in (a, b) for values in sweep.values()}
    if len(sizes) != 1:
        raise ValueError("Use the same sample count for every profile.")
    print(f"Protocol 1 | {sizes.pop()} samples per setting per pass | median tok/s")
    print()
    print("| Threads | Forward | Reverse | Change |")
    print("| ---: | ---: | ---: | ---: |")
    for n in a:
        x, y = statistics.median(a[n]), statistics.median(b[n])
        print(f"| {n} | {x:.2f} | {y:.2f} | {(y / x - 1) * 100:+.1f}% |")
    print()
    leaders = []
    for sweep in (a, b):
        best = max(sweep, key=lambda n: statistics.median(sweep[n]))
        if any(min(sweep[best]) <= max(sweep[n]) for n in sweep if n != best):
            print("Inconclusive: sample ranges touch or overlap at the top.")
            return
        leaders.append(best)
    if leaders[0] != leaders[1]:
        print("Inconclusive: the lead changed when the order was reversed.")
    else:
        print(f"Clear lead in both passes: {leaders[0]} requested threads.")


def read_report(path):
    try:
        # Bytes, because PowerShell 5.1 redirects output to a file as UTF-16.
        with path.open("rb") as stream:
            return bounded_json(stream)
    except (OSError, ValueError, RecursionError) as exc:
        raise ValueError("Cannot read the benchmark JSON.") from exc


def _sample_range(samples):
    if not isinstance(samples, list) or not samples:
        return None
    rates = []
    for sample in samples:
        if not isinstance(sample, dict) or not _number(sample.get("tps")):
            return None
        rates.append(sample["tps"])
    return min(rates), max(rates)


def summary(path, ranges=False):
    report = read_report(path)
    profiles = report.get("profiles") if isinstance(report, dict) else None
    if (not isinstance(profiles, list) or not profiles
            or type(report.get("protocol")) is not int or report["protocol"] != 1
            or not all(isinstance(p, dict) for p in profiles)):
        raise ValueError("Expected a Protocol 1 report with benchmark profiles.")

    print("| Threads | Samples | Median tok/s |"
          + (" Min tok/s | Max tok/s |" if ranges else ""))
    print("| ---: | ---: | ---: |" + (" ---: | ---: |" if ranges else ""))
    outside = []
    for number, profile in enumerate(profiles, 1):
        threads = profile.get("threads")
        samples = profile.get("samples")
        median = profile.get("median_tps")
        count = len(samples) if isinstance(samples, list) else "n/a"
        if type(threads) is not int or threads < 1:
            threads = "n/a"
        rate = "n/a"
        if type(median) in (int, float) and 0 <= median <= sys.float_info.max:
            rate = f"{median:.2f}"
        row = f"| {threads} | {count} | {rate} |"
        if ranges:
            bounds = _sample_range(samples)
            row += f" {bounds[0]:.2f} | {bounds[1]:.2f} |" if bounds else " n/a | n/a |"
            if bounds and rate != "n/a" and not bounds[0] <= median <= bounds[1]:
                outside.append(f"row {number} (threads: {threads})")
        print(row)
    for name in outside:
        print(f"Warning: {name}: the recorded median is outside the recorded sample range."
              " The table shows both as recorded.", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("catalog", help="Search the planning catalog offline").add_argument("query", nargs="?", default="")
    listing = sub.add_parser("models", help="List IDs from a local server")
    c = sub.add_parser("chat", help="Chat with an optional UTF-8 file")
    c.add_argument("model")
    c.add_argument("--file", type=Path)
    for command in (listing, c):
        command.add_argument("--engine", choices=["ollama", *SERVERS], default="ollama")
        command.add_argument("--port", type=int, help="Override the local v1 server port")
    b = sub.add_parser("bench", help="Sweep requested threads on Ollama")
    b.add_argument("model")
    b.add_argument("--threads", nargs="+", type=int, default=[2, 4])
    b.add_argument("--runs", type=int, default=3)
    b.add_argument("--out", type=Path)
    s = sub.add_parser("summary", help="Print a Protocol 1 report as Markdown offline")
    s.add_argument("report", type=Path)
    s.add_argument("--ranges", action="store_true", help="Include min and max sample tok/s")
    pair = sub.add_parser("compare", help="Check forward and reverse Protocol 1 sweeps")
    pair.add_argument("forward", type=Path)
    pair.add_argument("reverse", type=Path)
    bench_json = sub.add_parser("import-llama", help="Print llama-bench JSON as Markdown offline")
    bench_json.add_argument("file", type=Path)
    sub.add_parser("demo", help="Try a synthetic comparison without a server")
    sub.add_parser("doctor", help="Inspect hardware and required files offline")
    inv = sub.add_parser("inventory", help="List local weight files without reading their content")
    inv.add_argument("folder", nargs="?", type=Path, default=Path(__file__).resolve().parent / "Models")
    args = parser.parse_args()
    if args.cmd == "inventory":
        from portable import inventory
        if not args.folder.is_dir():
            raise ValueError("Create Models beside NoxForge or pass a folder.")
        print(json.dumps(inventory(args.folder), indent=2))
        return
    if args.cmd == "doctor":
        from local_tools import doctor
        print(json.dumps(doctor(), indent=2))
        return
    if args.cmd == "demo":
        folder = Path(__file__).resolve().parent / "examples"
        print("Synthetic example only. No hardware was measured.\n")
        return compare(read_report(folder / "forward.json"), read_report(folder / "reverse.json"))
    if args.cmd == "compare":
        return compare(read_report(args.forward), read_report(args.reverse))
    if args.cmd == "summary":
        return summary(args.report, ranges=args.ranges)
    if args.cmd == "import-llama":
        from llama_bench import report
        return report(read_report(args.file))
    if args.cmd == "catalog":
        return catalog(args.query)
    if args.cmd in ("models", "chat"):
        if args.engine != "ollama":
            port = args.port if args.port is not None else SERVERS[args.engine]
            if not 1 <= port <= 65535:
                parser.error("Expected port 1–65535")
            names = v1_models(port)
            if args.cmd == "models":
                print("\n".join(names) or "No models returned.")
                return
            if args.model not in names:
                raise ValueError("Select an exact ID from models with the same engine.")
            return chat(args.model, args.file, port)
        if args.port is not None:
            parser.error("--port requires a v1 engine")
    if args.cmd == "models":
        print("\n".join(models()) or "No local models found.")
        return
    check(args.model)
    if args.cmd == "chat":
        chat(args.model, args.file)
    else:
        report = bench(args.model, args.threads, args.runs)
        if args.out:
            with args.out.open("x", encoding="utf-8") as f:
                json.dump(report, f, indent=2)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
    except ConnectionRefusedError:
        raise SystemExit("Start the selected local server and check its port.")
    except (OSError, ValueError, KeyError, IndexError, TypeError, http.client.HTTPException) as exc:
        raise SystemExit(f"NoxForge: {exc}")
