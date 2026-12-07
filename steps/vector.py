"""
NHÁNH VECTOR

  vectorizer : filtered_tokens -> vectors  (list[list[float]], mỗi câu 1 vector)
  scorer     : vectors         -> scores   ({chỉ số câu: điểm})  <- giống nhánh đồ thị
"""
from functools import lru_cache
from core import step


def _demo_vectors(filtered_tokens, dim=4):
	return [[round(len(t) / (j + 1), 2) for j in range(dim)] for t in filtered_tokens]


# ------------------------------ VECTOR HÓA ------------------------------
@step("vectorizer", "bow", requires=["filtered_tokens"], provides=["vectors"])
def vec_bow(filtered_tokens):
	# TODO: Bag-of-Words
	return _demo_vectors(filtered_tokens)


@step("vectorizer", "tfidf", requires=["filtered_tokens"], provides=["vectors"])
def vec_tfidf(filtered_tokens):
	# TODO: TF-IDF (fit trên các câu của văn bản này)
	return _demo_vectors(filtered_tokens)


@lru_cache(maxsize=None)
def _load_model(model_name):
	# TODO: nạp model thật (PhoBERT, sentence-transformers, ...)
	# lru_cache -> mỗi model chỉ nạp 1 lần dù hàm bên dưới được gọi nhiều lần
	print(f"      (nạp model '{model_name}' - chỉ in 1 lần)")
	return object()


@step("vectorizer", "embedding", requires=["filtered_tokens"], provides=["vectors"])
def vec_embedding(filtered_tokens, model_name="phobert-base"):
	model = _load_model(model_name)  # noqa: F841
	# TODO: model.encode([" ".join(t) for t in filtered_tokens])
	return _demo_vectors(filtered_tokens)


# ------------------------------ CHẤM ĐIỂM ------------------------------
@step("scorer", "centroid", requires=["vectors"], provides=["scores"])
def score_centroid(vectors):
	# TODO: cosine(vector câu, vector trung bình)
	return {i: round(sum(v), 3) for i, v in enumerate(vectors)}


@step("scorer", "position_weighted", requires=["vectors"], provides=["scores"])
def score_position(vectors, alpha=1.0):
	# TODO: điểm centroid * trọng số vị trí
	return {i: round(sum(v) / (i + 1) ** alpha, 3) for i, v in enumerate(vectors)}
