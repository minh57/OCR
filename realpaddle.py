from paddleocr import PaddleOCR
import json

ocr = PaddleOCR(
    use_doc_orientation_classify = False, # Nhận biết xem tài liệu có bị xoay hay ko
    use_doc_unwarping = False, # Nhận biết xem tài liệu có bị cong hay ko
    use_textline_orientation = False, # Phát hiện hướng của từng dòng chữ
    engine = "paddle"
)

result = ocr.predict("table2.png")

# Chuyển polygon 4 điểm thành box đơn giản
def polygon_to_bbox(poly):
    points = poly.tolist() if hasattr(poly,"tolist") else poly #hasattr là hàm check object xem nó có cái thuộc tính đó ko

    xs =  [p[0] for p in points]
    ys =  [p[1] for p in points]

    return {
        "x_min": int(min(xs)),
        "y_min": int(min(ys)),
        "x_max": int(max(xs)),
        "y_max": int(max(ys))
    }

output_json = {}
blocks = []

for res in result:
    raw = res.json["res"]
    texts = raw["rec_texts"]
    polys = raw["rec_polys"]
    

    for i,text in enumerate (texts):
        block = {
            "text": text,
            "bbox": polygon_to_bbox(polys[i])
        }
        output_json.append(block)

print(blocks)
    