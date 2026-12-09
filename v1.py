import re
import numpy as np


LONG_TEXT = (
	"Four score and seven years ago our fathers brought forth on this continent, a new nation, "
	"conceived in Liberty, and dedicated to the proposition that all men are created equal. "
	"Now we are engaged in a great civil war, testing whether that nation, or any nation so "
	"conceived and so dedicated, can long endure. We are met on a great battle-field of that war. "
	"We have come to dedicate a portion of that field, as a final resting place for those who here "
	"gave their lives that that nation might live. It is altogether fitting and proper that we "
	"should do this. But, in a larger sense, we can not dedicate — we can not consecrate — "
	"we can not hallow — this ground. The brave men, living and dead, who struggled here, have "
	"consecrated it, far above our poor power to add or detract. The world will little note, nor "
	"long remember what we say here, but it can never forget what they did here. It is for us the "
	"living, rather, to be dedicated here to the unfinished work which they who fought here have "
	"thus far so nobly advanced."
)

SHORT_TEXT = (
	"Artificial intelligence transforms model design and data analysis. "
	"Artificial intelligence uses learning algorithms to solve problems. "
	"Learning improves model performance in healthcare. "
	"Data supports healthcare services and business growth."
)

STOP_LIST = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
			 "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
			 "will", "with"}


def split_sentences(text):
	"""Cắt sau dấu . ! ? nếu theo sau là khoảng trắng và chữ hoa (luật tự viết, rất thô)."""
	parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())
	return [p.strip() for p in parts if p.strip()]


def tokenize(sentence):
	"""Viết thường rồi lấy các chuỗi chữ cái; giữ gạch nối trong từ ghép (battle-field)."""
	return re.findall(r"[a-z]+(?:-[a-z]+)*", sentence.lower())


def stop_word(sentences) -> list[list]:
	return [
		[token for token in tokenize(sentence) if token not in STOP_LIST]
		for sentence in sentences
	]


def build_graph(tokens):
	n = len(tokens)
	W = [[0.0] * n for _ in range(n)]

	for i in range(n):
		for j in range(i + 1, n):
			W[i][j] = W[j][i] = float(len(set(tokens[i]) & set(tokens[j])))

	return W

def build_graph_unweighted(tokens):
	n = len(tokens)
	sets = [set(t) for t in tokens]
	A = [[0.0] * n for _ in range(n)]

	for i in range(n):
		for j in range(i + 1, n):
			if sets[i] & sets[j]:
				A[i][j] = A[j][i] = 1.0

	return A


def build_graph_unweighted(tokens):
	n = len(tokens)
	sets = [set(t) for t in tokens]
	A = [[0.0] * n for _ in range(n)]

	for i in range(n):
		for j in range(i + 1, n):
			if sets[i] & sets[j]:
				A[i][j] = A[j][i] = 1.0

	return A


def page_rank_matrix_np(A, damping=0.85, epsilon=1e-6, max_iterations=100_000):
	A = np.asarray(A, dtype=float)
	n = A.shape[0]
	deg = A.sum(axis=1)
	deg[deg == 0] = 1  # tránh chia 0 với node cô lập
	M = A / deg[:, None]  # chia mỗi hàng cho bậc của nó
	base = (1 - damping) / n
	rank = np.full(n, 1 / n)

	for _ in range(max_iterations):
		new_rank = base + damping * (M.T @ rank)  # nhân ma trận với vector
		if np.abs(new_rank - rank).max() < epsilon:
			return new_rank
		rank = new_rank

	return rank


def build_data(tokens: list) -> dict[str, list[str]]:
	token_sets = [set(t) for t in tokens]
	graph = {f"s{i}": [] for i in range(len(tokens))}
	for i in range(len(token_sets)):
		for j in range(i+ 1, len(token_sets)):
			if token_sets[i] & token_sets[j]:
				graph[f"s{i}"].append(f"s{j}")
				graph[f"s{j}"].append(f"s{i}")
	return graph


def page_rank_unweighted(
	graph: dict[str, list[str]],
	damping: float = 0.85,
	epsilon: float = 1e-6,
	max_iterations: int = 100_000,
) -> dict[str, float]:
	n = len(graph)

	degree = {node: len(neighbors) for node, neighbors in graph.items()}
	rank = dict.fromkeys(graph, 1)
	base = (1 - damping) / n

	for _ in range(max_iterations):
		new_rank = {
			node: base + damping * sum(rank[nb] / degree[nb] for nb in neighbors)
			for node, neighbors in graph.items()
		}
		error = max(abs(new_rank[node] - rank[node]) for node in graph)
		rank = new_rank
		if error < epsilon:
			break
	
	return [value for _, value in rank.items()]


def print_matrix(W):
	n = len(W)
	print("      " + "".join(f"S{j+1:<5d}" for j in range(n)))
	for i in range(n):
		print(f"S{i+1:<4d} " + "".join(f"{W[i][j]:<6.0f}" for j in range(n)))


if __name__ == "__main__":
	sentences = split_sentences(SHORT_TEXT)
	for i, s in enumerate(sentences, 1):
		print(f" S{i}: {s}")

	graph = build_graph(stop_word(sentences))
	page_rank = page_rank_unweighted(build_data(stop_word(sentences)))

	print()
