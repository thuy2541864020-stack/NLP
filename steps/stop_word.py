from core import step


_DEMO_STOP = {"là", "và", "của", "các", "những", "thì", "một"}


@step("stopword", "vn_list", requires=["tokens"], provides=["filtered_tokens"])
def stopword_list(tokens, path=None):
	# TODO: đọc danh sách stopword từ `path`
	return [[t for t in sent if t not in _DEMO_STOP] for sent in tokens]


@step("stopword", "tfidf", requires=["tokens"], provides=["filtered_tokens"])
def stopword_tfidf(tokens, threshold=0.1):
	# TODO: bỏ từ có TF-IDF < threshold
	return [[t for t in sent if t not in _DEMO_STOP] for sent in tokens]


@step("stopword", "pos", requires=["tokens"], provides=["filtered_tokens"])
def stopword_pos(tokens, keep=("N", "V")):
	# TODO: chỉ giữ từ có POS thuộc `keep`
	return [[t for t in sent if t not in _DEMO_STOP] for sent in tokens]
