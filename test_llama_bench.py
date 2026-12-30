import copy
import io
import json
import statistics
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import noxforge as nx

EXAMPLE = Path(__file__).resolve().parent / "examples" / "llama-bench.json"


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def run_import(self, rows, encoding="utf-8"):
        """Run the command; self.out and self.err hold what it printed, also when it fails."""
        text = rows if isinstance(rows, str) else json.dumps(rows)
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(nx, "request", side_effect=AssertionError("offline only")),
            redirect_stdout(io.StringIO()) as out,
            redirect_stderr(io.StringIO()) as err,
        ):
            path = Path(folder) / "run.json"
            path.write_bytes(text.encode(encoding))
            try:
                with patch("sys.argv", ["noxforge.py", "import-llama", str(path)]):
                    nx.main()
            finally:
                self.out, self.err = out.getvalue(), err.getvalue()

    def refused(self, rows, why):
        with self.assertRaisesRegex(ValueError, why) as caught:
            self.run_import(rows)
        self.assertEqual((self.out, self.err), ("", ""))
        return str(caught.exception)

    def measured(self, row, times):
        rates = [(row["n_prompt"] + row["n_gen"]) * 1e9 / ns for ns in times]
        return {**row, "samples_ns": times, "samples_ts": [float(f"{rate:.6g}") for rate in rates],
                "avg_ts": round(statistics.fmean(rates), 6)}

    def test_mixed_file_keeps_the_separate_tests(self):
        self.run_import(self.rows)
        head = ("| Context depth (tokens) | Threads | GPU layers requested | Batch / micro-batch (tokens) "
                "| KV cache types | Samples | Median tok/s | Min tok/s | Max tok/s |\n"
                "| ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |\n")
        self.assertEqual(self.out, (
            "llama-bench report, separate from Protocol 1\n\n"
            "- Model: `synthetic 1B Q4_K - Medium`, 0.75 GiB\n"
            "- Backends: `CPU`\n"
            "- llama.cpp build: 13678 (`8fc662071`)\n"
            "\n### Prompt processing\n\n"
            "| Prompt tokens " + head +
            "| 512 | 0 | 4 | default | 2048 / 512 | f16 / f16 | 3 | 160.00 | 155.15 | 165.16 |\n"
            "| 512 | 0 | 8 | default | 2048 / 512 | f16 / f16 | 3 | 256.00 | 243.81 | 262.56 |\n"
            "\n### Token generation\n\n"
            "| Generated tokens " + head +
            "| 128 | 0 | 4 | default | 2048 / 512 | f16 / f16 | 3 | 16.00 | 15.80 | 16.20 |\n"
            "| 128 | 0 | 8 | default | 2048 / 512 | f16 / f16 | 3 | 14.22 | 13.91 | 14.38 |\n"))
        self.assertEqual(self.err, "Skipped 1 combined -pg row: one rate for both phases cannot be split.\n")

    def test_one_kind_of_test_prints_one_table_and_no_warning(self):
        for rows, shown, absent in ((self.rows[:2], "Prompt processing", "Token generation"),
                                    (self.rows[2:4], "Token generation", "Prompt processing")):
            self.run_import(rows)
            self.assertIn(shown, self.out)
            self.assertNotIn(absent, self.out)
            self.assertEqual(self.err, "")

    def test_only_combined_rows(self):
        self.refused(self.rows[4:], "Only combined -pg rows")

    def test_machine_identifiers_stay_out(self):
        hidden = {"cpu_info": "secret-cpu", "gpu_info": "secret-gpu", "devices": "secret-device",
                  "model_filename": "/home/secret/model.gguf", "test_time": "2031-12-31T00:00:00Z",
                  "cpu_mask": "0xsecret", "tensor_buft_overrides": "secret=CPU"}
        self.run_import([{**row, **hidden} for row in self.rows])
        self.assertNotRegex(self.out + self.err, "secret|2031")
        for name in hidden:
            if name != "test_time":
                rows = [self.rows[0], {**self.rows[1], name: "secret"}]
                self.assertNotIn("secret", self.refused(rows, f"Rows 1 and 2 differ in {name}"))

    def test_an_unknown_field_name_is_not_repeated(self):
        for secret in ("sk-secret-token", "/home/secret/model.gguf", "secret\nline"):
            with self.subTest(name=secret):
                why = self.refused([self.rows[0], {**self.rows[1], secret: 1}], "^Row 2 has 1 unknown field")
                self.assertNotIn("secret", why)

    def test_cache_types_are_plain_names(self):
        for name in ("type_k", "type_v"):
            for text in ("<img src=x>", "[f16](x)", "**f16**", "&lt;", "f16\\", "~~f16~~", "f16 x"):
                with self.subTest(field=name, text=text):
                    why = self.refused([{**self.rows[0], name: text}], f"^Row 1: {name} is not ")
                    self.assertNotIn(text, why)
            for text in ("f16", "bf16", "q8_0", "q4_K", "iq4_nl"):
                with self.subTest(field=name, text=text):
                    self.run_import([{**self.rows[0], name: text}])
                    self.assertIn(text, self.out)

    def test_a_bad_row_anywhere_prints_nothing(self):
        changes = [{name: None} for name in self.rows[0]]
        changes += [{"n_threads": 0}, {"n_threads": True}, {"n_threads": 4.0}, {"n_prompt": -1},
                    {"n_prompt": 0, "n_gen": 0}, {"repack": 1}, {"avg_ts": float("nan")},
                    {"model_type": "a`b"}, {"model_type": "a\nb"}, {"model_type": "modèle"}, {"type_k": "f16 | x"}, {"backends": " "},
                    {"samples_ns": []}, {"samples_ns": [0, 1, 2]}, {"samples_ts": [1.0]},
                    {"samples_ts": [1.0, 1.0, 1.0]}, {"avg_ts": 1.0}, {"type_act": "f32"}]
        for position in range(len(self.rows)):
            for change in changes:
                with self.subTest(row=position + 1, change=change):
                    rows = copy.deepcopy(self.rows)
                    rows[position].update(change)
                    self.refused(rows, rf"^Row {position + 1}\b")
            for name in self.rows[0]:
                with self.subTest(row=position + 1, missing=name):
                    rows = copy.deepcopy(self.rows)
                    del rows[position][name]
                    self.refused(rows, f"^Row {position + 1} lacks fields: '{name}'")
            self.refused([*self.rows[:position], "row", *self.rows[position + 1:]], f"^Row {position + 1} ")

    def test_rows_that_the_tables_cannot_tell_apart(self):
        first = self.rows[0]
        self.refused([first, first], "Rows 1 and 2 have the same settings")
        for change in ({"flash_attn": 1}, {"model_type": "other"}, {"build_number": 1}, {"model_size": 1}):
            with self.subTest(change=change):
                self.refused([first, {**first, **change}], f"Rows 1 and 2 differ in {next(iter(change))}")
        for change in ({"n_depth": 1}, {"n_gpu_layers": 0}, {"n_batch": 1}, {"n_ubatch": 1}, {"type_v": "q8_0"}):
            with self.subTest(change=change):
                self.run_import([first, {**first, **change}])

    def test_speeds_as_llama_bench_rounds_them(self):
        # Six significant digits in samples_ts: whole numbers for a fast test, few decimals for a slow one.
        for times in ([333], [7 * 10**12, 11 * 10**12], [123456789, 987654321, 555555555]):
            with self.subTest(times=times):
                self.run_import([self.measured(self.rows[0], times)])

    def test_other_files(self):
        for rows in ([], {}, None, {"protocol": 1, "profiles": []}):
            with self.subTest(rows=rows):
                self.refused(rows, "llama-bench -o json")
        self.refused("[{", "Cannot read the benchmark JSON")

    def test_file_redirected_by_powershell(self):
        self.run_import(self.rows, "utf-16")
        self.assertIn("### Token generation", self.out)


if __name__ == "__main__":
    unittest.main()
