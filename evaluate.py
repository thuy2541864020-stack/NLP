"""
ĐÁNH GIÁ - mỗi metric là 1 hàm: (summary, reference) -> dict[str, float]
Chỉ nhìn summary -> so được mọi phương pháp trên cùng thước đo.
"""
METRICS = {}


def metric(name):
	def deco(fn):
		METRICS[name] = fn
		return fn
	return deco


@metric("overlap")
def overlap(summary, reference):
	# TODO: thay/thêm ROUGE-1, ROUGE-2, ROUGE-L ...
	hit = len(set(summary) & set(reference))
	return {"precision": hit / max(len(summary), 1),
			"recall": hit / max(len(reference), 1)}


def evaluate(summary, reference, names):
	out = {}
	for n in names:
		out.update(METRICS[n](summary, reference))
	return out
