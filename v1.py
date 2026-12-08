import re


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


def stop_word(sentences):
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


def pagerank_unweighted(
	graph: list[list],
	damping: float = 0.85,
	epsilon: float = 0.000001,
	max_iterations: int = 100000,
):
	total_nodes = len(graph)
	iteration = 0

	# degree = {key: len(value) for key, value in graph.items()}
	degree = {}
	page_rank = {}

	for index, neighbors in enumerate(graph):
		degree[index] = sum(1 for weight in neighbors if weight > 0)
		page_rank[index] = 0

	while iteration < max_iterations:
		new_page_rank = {}
		for key, value in graph.items():
			total = sum(page_rank[key]/degree[name] for name in value)

			new_page_rank[key] = ((1 - damping) / total_nodes + damping * total)

		# Calculate error
		error = max(
			abs(new_page_rank[key] - page_rank[key])
			for key in graph
		)

		print('Iteration:', iteration)
		print('PageRank:', page_rank)
		print('Error:', error)

		page_rank = new_page_rank
		iteration += 1

		if error < epsilon:
			break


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
	pagerank_unweighted(graph)

	print()
