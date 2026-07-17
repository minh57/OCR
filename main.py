import pdfplumber
import pandas as pd
import json
from paddleocr import PaddleOCR
import re

pdf_path = "chatbot/InputFile/QC5-3945-000N301011N201.pdf"

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    engine="paddle"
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
        print(text)
        bbox = polygon_to_bbox(polys[i])
        if text == str:
            start = bbox["x_max"]
            print("start: ",start)
            break

    for i, text in enumerate(texts):

        print(text)
        bbox2 = polygon_to_bbox(polys[i])
        end = bbox2["x_min"]
        print("end: ", end)
        if abs(end - start) < 50:
            output_json[str] = {
                'value': text,
                'y_value': end
            }
            break

output_json = {}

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
        # Table 1 + 2: Lấy ra dữ liệu đoạn material
        if(word["text"] == "MANUFCTRER"):
            bboxTable1 = [word["x0"],word["top"] - 20 ,word["x0"] +60,pdfHeight]
            cropped = page.crop(bboxTable1)
            image = cropped.to_image(resolution=300)
            image.save("table1.png") # Cung cấp key cho các trường thông tin bắt đầu từ material
            
            bboxTable2 = [word["x0"]+60,word["top"]-20,word["x0"]+250,pdfHeight]
            cropped = page.crop(bboxTable2)
            image = cropped.to_image(resolution=300)
            image.save("table2.png")


            result1 = ocr.predict("table1.png")
            result2 = ocr.predict("table2.png")

            # Lấy ra key của dữ liệu từ bảng 1
            for res in result1:
                raw = res.json["res"]
                texts = raw["rec_texts"]
                polys = raw["rec_polys"]       
                
                for i,text in enumerate (texts):
                    output_json[text] = {
                        "value": None,
                        "y_value": (polygon_to_bbox(polys[i])["y_max"] + polygon_to_bbox(polys[i])["y_min"])/2 
                    }
                    # print("key: ",(polygon_to_bbox(polys[i])["y_max"] + polygon_to_bbox(polys[i])["y_min"])/2 )

            # Lấy dữ liệu cho các value và append vào mảng value_items
            value_items = []
            for res in result2:
                raw = res.json["res"]
                value_texts = raw["rec_texts"]
                value_polys = raw["rec_polys"]

                for i, value_text in enumerate(value_texts):
                    value_bbox = polygon_to_bbox(value_polys[i])

                    value_center_y = (value_bbox["y_max"] + value_bbox["y_min"]) / 2
                    # print(value_center_y)
                    value_items.append({
                        "text": value_text,
                        "bbox": {
                            "y_min": value_bbox["y_min"],
                            "y_max": value_bbox["y_max"]
                        },
                        "center_y": value_center_y
                    })
            

            # Ghép dữ liệu key value có tọa độ tương ứng
            for item in value_items:
                value_txt = item["text"]
                value_center_y = item["center_y"]

                for key_text,key_info in output_json.items():
                    key_center_y = key_info["y_value"]
                    if(abs(key_center_y - value_center_y) < 5):
                        output_json[key_text]["value"] = value_txt


            print("1. ",output_json)            

        # Lấy ra dữ liệu đoạn notes
        if(word["text"] == "NOTES"):
            note_output = []
            x = 0
            top = word["bottom"]
            start = word["x0"]
            for i in range(0,len(filtered_words)):
                if (i+1) < len(filtered_words):
                    if "REGRIND" in  filtered_words[i]["text"] and (abs(filtered_words[i]["x0"] - start) < 5):
                        note_output.append(filtered_words[i]["text"])
                        x = filtered_words[i]["x1"]
                        top = filtered_words[i]["top"]
                    if (x != 0) and (abs(filtered_words[i]["x0"] - x) < 10) and (abs(filtered_words[i]["top"] - top) < 10):
                        note_output.append(filtered_words[i]["text"])
                        x = filtered_words[i]["x1"]
                        # print("x: ",x)
                        # print("x2: ",filtered_words[i]["x0"])
                        # print(note_output)
            match = re.search(r"(\d+)\s*%"," ".join(note_output))
            output_json["Regrinding Rate "] = {
                "value": match.group(),
                "y_value": top
            }
            print("2. ",output_json)

        # Table 3: Drawing info như kiểu date
        if(word["text"] == "DATE"):
            bbox = (word["x0"],word["top"],word["x0"] + 240,page.height)
            cropped = page.crop(bbox)
            image = cropped.to_image(resolution=300)
            image.save("table3.png")
            result = ocr.predict("table3.png")
            arrs = ["REV.","PARTS NO."]
            for res in result:
                raw = res.json["res"]
                texts = raw["rec_texts"]
                polys = raw["rec_polys"]
                start = 0
                for arr in arrs:
                    get_REV_PaNo_PaName(polys,texts,arr)

            print("3. ",output_json) 

