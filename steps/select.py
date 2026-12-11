"""
HẬU XỬ LÝ (dùng chung cho mọi phương pháp)

  selector : scores + sentences -> summary  (giữ thứ tự câu gốc)
"""
import math
from core import step


def _pick(scores, sentences, k):
	best = sorted(scores, key=scores.get, reverse=True)[:k]
	return [sentences[i] for i in sorted(best)]


# @step("selector", "top_k", requires=["scores", "sentences"], provides=["summary"])
def select_top_k(scores, sentences, k=2):
	return _pick(scores, sentences, k)


# @step("selector", "ratio", requires=["scores", "sentences"], provides=["summary"])
# def select_ratio(scores, sentences, ratio=0.3):
# 	return _pick(scores, sentences, max(1, math.ceil(len(sentences) * ratio)))
