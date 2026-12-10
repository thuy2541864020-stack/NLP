import numpy as np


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


def page_rank_matrix_np(B, damping=0.85, epsilon=1e-6, max_iterations=100_000):
	A = np.asarray(B, dtype=float)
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
