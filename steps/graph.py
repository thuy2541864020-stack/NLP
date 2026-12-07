"""
NHÁNH ĐỒ THỊ

  graph  : filtered_tokens -> graph   ({"nodes", "edges": [(u, v, w)], "weighted"})
  ranker : graph           -> scores  ({chỉ số câu: điểm})
"""
from itertools import combinations
from core import step


# ------------------------------ DỰNG ĐỒ THỊ ------------------------------
@step("graph", "unweighted", requires=["filtered_tokens"], provides=["graph"])
def graph_unweighted(filtered_tokens):
	# TODO: nối 2 câu nếu có từ chung, w = 1
	nodes = list(range(len(filtered_tokens)))
	return {"nodes": nodes, "edges": [(i, j, 1.0) for i, j in combinations(nodes, 2)],
			"weighted": False}


@step("graph", "weighted_overlap", requires=["filtered_tokens"], provides=["graph"])
def graph_weighted_overlap(filtered_tokens):
	# TODO: w = số từ chung / (log|Si| + log|Sj|)  (công thức TextRank)
	nodes = list(range(len(filtered_tokens)))
	return {"nodes": nodes, "edges": [(i, j, 0.5) for i, j in combinations(nodes, 2)],
			"weighted": True}


@step("graph", "weighted_cosine", requires=["filtered_tokens"], provides=["graph"])
def graph_weighted_cosine(filtered_tokens, min_sim=0.0):
	# TODO: w = cosine(TF-IDF câu i, câu j), bỏ cạnh < min_sim
	nodes = list(range(len(filtered_tokens)))
	return {"nodes": nodes, "edges": [(i, j, 0.3) for i, j in combinations(nodes, 2)],
			"weighted": True}


# ------------------------------ XẾP HẠNG ------------------------------
@step("ranker", "pagerank", requires=["graph"], provides=["scores"])
def rank_pagerank(graph, d=0.85, iters=50):
	# TODO: PageRank thật. Hiện tại: tổng trọng số cạnh (giả)
	scores = {n: 0.0 for n in graph["nodes"]}
	for u, v, w in graph["edges"]:
		scores[u] += w
		scores[v] += w
	return scores


@step("ranker", "degree", requires=["graph"], provides=["scores"])
def rank_degree(graph):
	# TODO: degree centrality
	scores = {n: 0.0 for n in graph["nodes"]}
	for u, v, _ in graph["edges"]:
		scores[u] += 1
		scores[v] += 1
	return scores
