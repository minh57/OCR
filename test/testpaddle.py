# Use PaddlePaddle for inference
from paddleocr import PaddleOCR
import json

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    engine="paddle",
)

result = ocr.predict("table2.png")

def polygon_to_bbox(poly):
    # Chuyển polygon 4 điểm thành bbox đơn giản

    points = poly.tolist() if hasattr(poly,"tolist") else poly #hasattr là việc kiểm tra xem cái object đang xét có thuộc tính nào đó ko

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]

    return {
        "x_min": int(min(xs)),
        "y_min": int(min(ys)),
        "x_max": int(max(xs)),
        "y_max": int(max(ys)),
        "polygon": [[int(x), int(y)] for x, y in points]
    }

all_pages = []

for res in result:
    raw = res.json["res"]
    texts = raw["rec_texts"]
    scores = raw["rec_scores"]
    polys = raw["rec_polys"]

    blocks = []

    for i, text in enumerate (texts):
        block = {
            "index": i,
            "text" : text,
            "confidence": float(scores[i]),
            "bbox": polygon_to_bbox(polys[i])
        }
        blocks.append(block)
        
    page_data = {
        "input_path": raw.get("input_path"),
        "total_blocks": len(blocks),
        "blocks": blocks,
    }

    all_pages.append(page_data)


output_json = {
    "file": "table2.png",
    "ocr_engine": "PaddleOCR",
    "pages": all_pages,
}

with open("table2_ocr_raw.json", "w", encoding="utf-8") as f:
    json.dump(output_json, f, ensure_ascii=False, indent=2)

print(json.dumps(output_json, ensure_ascii=False, indent=2))
