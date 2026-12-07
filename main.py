"""
python main.py                -> chạy 3 demo bên dưới
Muốn đổi thí nghiệm: chỉ sửa configs/experiment.json, KHÔNG sửa code.
"""
import json

import steps  # noqa: F401  (đăng ký mọi hàm step)
from core import Pipeline, PipelineError, available
from experiment import Experiment, print_table


# DATASET = [{"text": TEXT,
# 			"reference": ["TextRank dùng đồ thị để xếp hạng câu",
# 						  "Các câu quan trọng được chọn làm tóm tắt"]}]

with open("configs/experiment.json", encoding="utf-8") as f:
	CFG = json.load(f)

if __name__ == "__main__":
	print("Các step đã đăng ký:")
	for t, names in available().items():
		print(f"  {t:10s}: {names}")

	# 1) Xem flow 1 pipeline
	print("\n### DEMO 1 - chạy 1 pipeline, in IN/OUT")
	doc = Pipeline(CFG["single"], verbose=True).run(TEXT)
	print("\nTrace:", doc.trace)

	# # 2) Ghép sai -> bị chặn trước khi chạy
	# print("\n### DEMO 2 - ghép sai: vectorizer rồi pagerank")
	# try:
	# 	Pipeline({"splitter": "regex", "tokenizer": "pyvi", "stopword": "vn_list",
	# 			  "vectorizer": "tfidf", "ranker": "pagerank", "selector": "top_k"})
	# except PipelineError as e:
	# 	print("Bị chặn:", e)

	# # 3) So sánh mọi tổ hợp trong config
	# print("\n### DEMO 3 - so sánh các tổ hợp")
	# exp = Experiment(CFG["methods"], CFG["metrics"])
	# rows = exp.run(DATASET)
	# print(f"{len(rows)} tổ hợp | bước chạy thật: {exp.ran} | lấy từ cache: {exp.reused}\n")
	# print_table(rows)
