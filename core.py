"""
LÕI HỆ THỐNG - toàn bộ "khung" nằm trong file này, ~120 dòng.

  1. Document  : hợp đồng dữ liệu, đi xuyên suốt pipeline
  2. @step     : đăng ký 1 hàm vào REGISTRY kèm requires/provides
  3. Pipeline  : dựng từ config -> kiểm tra ghép bước -> chạy, in IN/OUT

Quy ước cho MỌI hàm step:
  - tham số đầu vào  = đúng tên các trường trong `requires`
  - tham số thêm     = lấy từ config (vd k=2), nên có giá trị mặc định
  - giá trị trả về   = trường trong `provides` (nhiều trường -> trả tuple)
  - xử lý theo LÔ: nhận cả danh sách câu, không phải từng câu
"""
from dataclasses import dataclass, field
from typing import Callable


# =============================== 1. DOCUMENT ===============================
@dataclass
class Document:
	raw_text: str
	sentences: list[str] = field(default_factory=list)
	tokens: list[list[str]] = field(default_factory=list)
	filtered_tokens: list[list[str]] = field(default_factory=list)
	graph: dict = field(default_factory=dict)            # nhánh đồ thị
	vectors: list[list[float]] = field(default_factory=list)  # nhánh vector
	scores: dict[int, float] = field(default_factory=dict)    # đầu ra chung
	summary: list[str] = field(default_factory=list)
	trace: list[str] = field(default_factory=list)


# =============================== 2. REGISTRY ===============================
@dataclass(frozen=True)
class StepSpec:
	step_type: str
	name: str
	fn: Callable
	requires: tuple[str, ...]
	provides: tuple[str, ...]


REGISTRY: dict[tuple[str, str], StepSpec] = {}


def step(step_type: str, name: str, requires: list[str], provides: list[str]):
	"""Decorator: @step("tokenizer", "pyvi", requires=["sentences"], provides=["tokens"])"""
	def deco(fn):
		key = (step_type, name)
		if key in REGISTRY:
			raise ValueError(f"Trùng tên step: {key}")
		REGISTRY[key] = StepSpec(step_type, name, fn, tuple(requires), tuple(provides))
		return fn
	return deco


def available(step_type: str | None = None):
	if step_type:
		return [n for (t, n) in REGISTRY if t == step_type]
	out: dict[str, list[str]] = {}
	for t, n in REGISTRY:
		out.setdefault(t, []).append(n)
	return out


# =============================== 3. PIPELINE ===============================
class PipelineError(Exception):
	pass


def _show(v, limit=90):
	s = repr(v)
	return s if len(s) <= limit else s[:limit] + " ..."


class Pipeline:
	"""
	config = {"splitter": "regex",
			  "tokenizer": "pyvi",
			  ...,
			  "selector": {"name": "top_k", "k": 2}}   # dict nếu có tham số
	Thứ tự key trong config = thứ tự chạy.
	"""

	def __init__(self, config: dict, verbose: bool = False):
		self.config = config
		self.verbose = verbose
		self.steps: list[tuple[StepSpec, dict]] = []
		for step_type, value in config.items():
			name, params = (value, {}) if isinstance(value, str) else \
						   (value["name"], {k: v for k, v in value.items() if k != "name"})
			if (step_type, name) not in REGISTRY:
				raise PipelineError(f"Không có '{name}' cho '{step_type}'. "
									f"Có sẵn: {available(step_type)}")
			self.steps.append((REGISTRY[(step_type, name)], params))
		self._validate()

	def _validate(self):
		"""Fail-fast: bước sau cần gì thì bước trước phải tạo ra rồi."""
		have = {"raw_text"}
		for spec, _ in self.steps:
			missing = [f for f in spec.requires if f not in have]
			if missing:
				raise PipelineError(f"[{spec.step_type}] '{spec.name}' cần {missing}, "
									f"nhưng hiện chỉ có {sorted(have)}")
			have.update(spec.provides)
		if "summary" not in have:
			raise PipelineError("Pipeline không tạo ra 'summary'")

	@property
	def label(self) -> str:
		return " → ".join(spec.name for spec, _ in self.steps)

	def step_keys(self) -> list[tuple]:
		"""Khóa định danh tiền tố pipeline sau mỗi bước (dùng cho cache)."""
		keys, acc = [], ()
		for spec, params in self.steps:
			acc = acc + ((spec.step_type, spec.name, tuple(sorted(params.items()))),)
			keys.append(acc)
		return keys

	def run_step(self, doc: Document, i: int) -> Document:
		spec, params = self.steps[i]
		inputs = {f: getattr(doc, f) for f in spec.requires}
		if self.verbose:
			print(f"\n  ▶ [{spec.step_type}] {spec.name} {params or ''}")
			for f, v in inputs.items():
				print(f"      IN  {f:16s}: {_show(v)}")
		result = spec.fn(**inputs, **params)
		outputs = result if len(spec.provides) > 1 else (result,)
		for f, v in zip(spec.provides, outputs):
			setattr(doc, f, v)
			if self.verbose:
				print(f"      OUT {f:16s}: {_show(v)}")
		doc.trace.append(f"{spec.step_type}={spec.name}")
		return doc

	def run(self, text: str) -> Document:
		if self.verbose:
			print(f"\n=== PIPELINE: {self.label} ===")
		doc = Document(raw_text=text)
		for i in range(len(self.steps)):
			doc = self.run_step(doc, i)
		return doc
