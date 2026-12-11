from core import step


# @step("graph", "unweighted", requires=["filtered_tokens"], provides=["graph"])
def build_graph_weighted(tokens):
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


def build_data(tokens: list[list[str]]) -> dict[str, list[str]]:
	token_sets = [set(t) for t in tokens]
	graph = {f"s{i}": [] for i in range(len(tokens))}
	for i in range(len(token_sets)):
		for j in range(i + 1, len(token_sets)):
			if token_sets[i] & token_sets[j]:
				graph[f"s{i}"].append(f"s{j}")
				graph[f"s{j}"].append(f"s{i}")
	return graph
