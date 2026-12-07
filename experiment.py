"""
THÍ NGHIỆM: sinh tổ hợp từ grid -> chạy -> đánh giá -> bảng so sánh.

Cache theo TIỀN TỐ: hai pipeline giống nhau ở k bước đầu thì k bước đó chỉ chạy 1 lần.
(áp dụng cho mọi bước, không riêng tiền xử lý: vd cùng 1 đồ thị nhưng khác ranker)
"""
import copy
import time
from itertools import product

from core import Document, Pipeline
from evaluate import evaluate


def expand(grid: dict) -> list[dict]:
	"""{"splitter": ["a", "b"], "graph": ["x"]} -> [{"splitter": "a", "graph": "x"}, ...]"""
	keys = list(grid)
	return [dict(zip(keys, combo)) for combo in product(*grid.values())]


def _name(v):
	return v if isinstance(v, str) else v["name"]


class Experiment:
	def __init__(self, methods: dict[str, dict], metrics: list[str], use_cache=True):
		self.methods = methods          # {"graph": grid, "vector": grid}
		self.metrics = metrics
		self.use_cache = use_cache
		self.cache: dict = {}
		self.ran = self.reused = 0      # thống kê số bước chạy thật / lấy từ cache

	def _run_cached(self, pipe: Pipeline, sid: int, text: str) -> Document:
		keys = pipe.step_keys()
		start, doc = 0, Document(raw_text=text)
		if self.use_cache:                                  # tìm tiền tố dài nhất đã có
			for i in range(len(keys) - 1, -1, -1):
				if (sid, keys[i]) in self.cache:
					doc, start = copy.deepcopy(self.cache[(sid, keys[i])]), i + 1
					self.reused += start
					break
		for i in range(start, len(keys)):
			doc = pipe.run_step(doc, i)
			self.ran += 1
			if self.use_cache:
				self.cache[(sid, keys[i])] = copy.deepcopy(doc)
		return doc

	def run(self, dataset: list[dict]) -> list[dict]:
		rows = []
		for method, grid in self.methods.items():
			for config in expand(grid):
				pipe = Pipeline(config)
				t0, totals = time.perf_counter(), {}
				for sid, sample in enumerate(dataset):
					doc = self._run_cached(pipe, sid, sample["text"])
					for k, v in evaluate(doc.summary, sample["reference"], self.metrics).items():
						totals[k] = totals.get(k, 0) + v
				rows.append({"method": method,
							 **{t: _name(v) for t, v in config.items()},
							 **{k: v / len(dataset) for k, v in totals.items()},
							 "time_ms": (time.perf_counter() - t0) * 1000})
		return rows


def print_table(rows: list[dict]):
	cols = list(dict.fromkeys(c for r in rows for c in r))     # hợp các cột, giữ thứ tự
	metric_cols = [c for c in cols if isinstance(rows[0].get(c), float)]
	tail = [c for c in ("selector",) if c in cols]                # bước chung cuối -> để cuối
	cols = [c for c in cols if c not in metric_cols + tail] + tail + metric_cols
	fmt = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)
	w = {c: max(len(c), *(len(fmt(r.get(c, "-"))) for r in rows)) for c in cols}
	head = " | ".join(c.ljust(w[c]) for c in cols)
	print(head + "\n" + "-" * len(head))
	for r in rows:
		print(" | ".join(fmt(r.get(c, "-")).ljust(w[c]) for c in cols))
