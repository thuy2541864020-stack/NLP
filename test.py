"""
V2 - Đồ thị câu + PageRank, Python thuần. Cạnh = độ tương đồng TextRank
(số từ trùng CHIA cho độ dài hai câu theo log).

Thay đổi so với V1 (chỉ đổi đúng một chỗ: công thức trọng số cạnh):
	V1:  w(i,j) = |Si giao Sj|
	V2:  w(i,j) = |Si giao Sj| / (log|Si| + log|Sj|)
Lý do: ở V1 câu dài có nhiều từ nên "tự nhiên" trùng nhiều -> được lợi. Chia cho độ dài để
câu ngắn mà trùng đúng ý không bị thiệt.

Chạy:  python v2_textrank_purepython.py

Nguồn:
- Công thức tương đồng câu và PageRank có trọng số (WS): Mihalcea & Tarau (2004),
  "TextRank: Bringing Order into Texts", EMNLP, mục 4.1 https://aclanthology.org/W04-3252/
  (câu Si được xem là tập Ni từ xuất hiện trong câu).
- PageRank (1-d)/N + d*sum ...: slide 8, Chương 4 (Summarization), môn NLP.
- d = 0.85, ngưỡng 0.0001: Mihalcea & Tarau (2004), mục 2.
- Teleport khi đỉnh không có cạnh: Manning et al. (2008) mục 21.2
  https://nlp.stanford.edu/IR-book/html/htmledition/pagerank-1.html
- 25 từ dừng: Manning et al. (2008), Hình 2.5.
"""

import math
import re
from collections import Counter

TEXT = (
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
REFERENCE = [1, 4, 8]
K = 3
D = 0.85
TOL = 1e-4
MAX_ITER = 100
STOP_LIST = {
	"a",
	"an",
	"and",
	"are",
	"as",
	"at",
	"be",
	"by",
	"for",
	"from",
	"has",
	"he",
	"in",
	"is",
	"it",
	"its",
	"of",
	"on",
	"that",
	"the",
	"to",
	"was",
	"were",
	"will",
	"with",
}


def split_sentences(text):
	parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())
	return [p.strip() for p in parts if p.strip()]


def tokenize(sentence):
	return re.findall(r"[a-z]+(?:-[a-z]+)*", sentence.lower())


def preprocess(sentence):
	"""Giống V1b: viết thường, tách từ, bỏ 25 từ dừng."""
	return [w for w in tokenize(sentence) if w not in STOP_LIST]


# ---------------------------------------------------------------- ĐIỂM MỚI CỦA V2
def textrank_similarity(words_i, words_j):
	"""
	Similarity(Si, Sj) = |{w : w thuộc Si và w thuộc Sj}| / (log|Si| + log|Sj|)
	Si, Sj là TẬP từ của câu. Cơ số log không ảnh hưởng thứ hạng: đổi cơ số chỉ nhân mọi
	trọng số với cùng một hằng số, mà PageRank lại chia cho tổng trọng số của từng đỉnh.
	"""
	si, sj = set(words_i), set(words_j)
	common = len(si & sj)
	denom = math.log(len(si)) + math.log(len(sj)) if si and sj else 0.0
	return common / denom if denom > 0 else 0.0


def build_graph(token_lists):
	n = len(token_lists)
	W = [[0.0] * n for _ in range(n)]
	for i in range(n):
		for j in range(i + 1, n):
			W[i][j] = W[j][i] = textrank_similarity(token_lists[i], token_lists[j])
	return W


# ----------------------------------------------------------------


def pagerank(W, d=D, tol=TOL, max_iter=MAX_ITER):
	n = len(W)
	out = [sum(row) for row in W]
	pr = [1.0 / n] * n
	for it in range(1, max_iter + 1):
		dangling = sum(pr[j] for j in range(n) if out[j] == 0)
		new = []
		for i in range(n):
			s = sum(pr[j] * W[j][i] / out[j] for j in range(n) if out[j] > 0)
			new.append((1 - d) / n + d * (s + dangling / n))
		change = max(abs(a - b) for a, b in zip(new, pr))
		pr = new
		if change < tol:
			return pr, it
	return pr, max_iter


def top_k(scores, k):
	return sorted(sorted(range(len(scores)), key=lambda i: -scores[i])[:k])


def rouge1_f(reference_text, summary_text):
	ref, hyp = Counter(tokenize(reference_text)), Counter(tokenize(summary_text))
	match = sum((ref & hyp).values())
	if match == 0:
		return 0.0
	r, p = match / sum(ref.values()), match / sum(hyp.values())
	return 2 * r * p / (r + p)


def print_matrix(W):
	n = len(W)
	print("      " + "".join(f"S{j+1:<6d}" for j in range(n)))
	for i in range(n):
		print(f"S{i+1:<4d} " + "".join(f"{W[i][j]:<7.3f}" for j in range(n)))


def main():
	sentences = split_sentences(TEXT)
	tokens = [preprocess(s) for s in sentences]
	print(
		"Số từ khác nhau |Si| sau khi bỏ từ dừng:",
		{f"S{i+1}": len(set(t)) for i, t in enumerate(tokens)},
	)

	# Ví dụ tính tay cho cặp S1-S2
	common = sorted(set(tokens[0]) & set(tokens[1]))
	a, b = len(set(tokens[0])), len(set(tokens[1]))
	print(
		f"\nVí dụ S1-S2: từ trùng {common} -> {len(common)} / (ln {a} + ln {b}) = "
		f"{len(common)} / ({math.log(a):.4f} + {math.log(b):.4f}) = "
		f"{textrank_similarity(tokens[0], tokens[1]):.4f}"
	)

	W = build_graph(tokens)
	print("\nMa trận trọng số TextRank W[i][j]:")
	print_matrix(W)
	pr, iters = pagerank(W)
	print(f"\nPageRank hội tụ sau {iters} vòng:")
	for i in sorted(range(len(pr)), key=lambda i: -pr[i]):
		print(f"  S{i+1:<3d} PR = {pr[i]:.4f}   tổng trọng số cạnh = {sum(W[i]):.3f}")
	chosen = top_k(pr, K)
	summary = " ".join(sentences[i] for i in chosen)
	reference = " ".join(sentences[i - 1] for i in REFERENCE)
	hits = len(set(i + 1 for i in chosen) & set(REFERENCE))
	print(
		f"\nTóm tắt chọn: {['S%d' % (i + 1) for i in chosen]}  |  trùng {hits}/{len(REFERENCE)} "
		f"câu với bản người làm  |  ROUGE-1 F1 = {rouge1_f(reference, summary):.4f}"
	)
	for i in chosen:
		print(f"  [S{i+1}] {sentences[i]}")


if __name__ == "__main__":
	main()
