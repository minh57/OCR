import pdfplumber
import pandas as pd
import json
from paddleocr import PaddleOCR
from extractTable import read_table_material,read_notes,read_dates,read_gear_info,read_washing_and_plating
import re

pdf_path = "chatbot/InputFile/MO/QC5-3945-000N301011N201.pdf"

ocr = PaddleOCR(
    text_detection_model_name="PP-OCRv6_medium_det",
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    engine="paddle",
    
    text_det_thresh=0.2,
    text_det_box_thresh=0.3,
    text_det_unclip_ratio=2.2

)

def polygon_to_bbox(poly):
    points = poly.tolist() if hasattr(poly,"tolist") else poly #hasattr là việc kiểm tra xem cái object đang xét có thuộc tính đó ko
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return {
        "x_min": int(min(xs)),
        "y_min": int(min(ys)),
        "x_max": int(max(xs)),
        "y_max": int(max(ys))
    }

def get_REV_PaNo_PaName(polys,texts,str):
    for i, text in enumerate (texts):
        # print(text)
        bbox = polygon_to_bbox(polys[i])
        if text == str:
            start = bbox["x_max"]
            # print("start: ",start)
            break

    for i, text in enumerate(texts):
        # print(text)
        bbox2 = polygon_to_bbox(polys[i])
        end = bbox2["x_min"]
        # print("end: ", end)
        if(str == "PARTS NO.") and (re.match(r'^\d', text)):
            continue
        if abs(end - start) < 50:
            output_json2[str] = {
                'value': text,
                'y_value': end
            }
            # print("succsess")
            break

output_json = {}
output_json1 = {}
output_json2 = {}
output_json3 = {}
output_json4 = {}

def read_pdf():
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]

        pdfHeight = page.height
        pdfWidth = page.width

        words = page.extract_words()

        filtered_words = [
            word for word in words
            if word["upright"] == True and word["direction"] == "ltr"
        ]

        bbox = []

        for word in filtered_words:
            # Table 1 + 2: Lấy ra dữ liệu đoạn material (Có ở bản vẽ của MO, PX)
            if(word["text"] == "MANUFCTRER"):
                print(word["text"])
                read_table_material(word,page,ocr,pdfHeight,polygon_to_bbox,output_json1)
                # print(output_json1)            

            # Lấy ra dữ liệu đoạn notes (Có tại bản vẽ của Mo)
            if(word["text"] == "NOTES"):
                read_notes(word,filtered_words,output_json)
                # print("2. ",output_json)

            # Table 3: Drawing info như kiểu date (Có ở bản vẽ của MO, PX)
            if(word["text"] == "DATE"):
                read_dates(word,page,ocr,get_REV_PaNo_PaName)
                # print("3. ",output_json2) 

            # Table 4: Gear Info (Có ở bản vẽ có Gear của MO)
            if(word["text"] == "DEDENDUM"):
                read_gear_info(word,page,ocr,output_json3,polygon_to_bbox)
                # print(output_json3)

            # Table 5: Plating Pre.Plating(Có ở bản vẽ của PX)
            if(word["text"] == "PRE.PLATING"):
                read_washing_and_plating(word,page,ocr,output_json4,polygon_to_bbox)


    output_json.update(output_json1)
    output_json.update(output_json2)
    output_json.update(output_json3)
    output_json.update(output_json4)

    print("Final",output_json)

    return output_json


