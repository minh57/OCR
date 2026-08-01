import re

# Sử dụng chung cho các Category chứa bảng material
def read_table_material(word,page,ocr,pdfHeight,polygon_to_bbox,output_json1):
        bboxTable1 = [word["x0"],word["top"] - 20 ,word["x0"] +60,pdfHeight]
        cropped = page.crop(bboxTable1)
        image = cropped.to_image(resolution=150)
        image.save("table1.png") # Cung cấp key cho các trường thông tin bắt đầu từ material
        
        bboxTable2 = [word["x0"]+60,word["top"]-20,word["x0"]+250,pdfHeight]
        cropped = page.crop(bboxTable2)
        image = cropped.to_image(resolution=150)
        image.save("table2.png")


        result1 = ocr.predict("table1.png")
        result2 = ocr.predict("table2.png")

        # Lấy ra key của dữ liệu từ bảng 1
        for res in result1:
            raw = res.json["res"]
            texts = raw["rec_texts"]
            polys = raw["rec_polys"]       
            
            for i,text in enumerate (texts):
                output_json1[text] = {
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
                print(value_text)

                value_text = value_text.strip()
                # Bỏ chuỗi rỗng hoặc chuỗi chỉ toàn ký tự đặc biệt
                if not value_text or not any(char.isalnum() for char in value_text):
                    continue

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

            for key_text,key_info in output_json1.items():
                key_center_y = key_info["y_value"]
                if(abs(key_center_y - value_center_y) < 5):
                    output_json1[key_text]["value"] = value_txt
        print(output_json1)

def read_notes(word,filtered_words,output_json):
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
    if x != 0:
        match = re.search(r"(\d+)\s*%"," ".join(note_output))
        output_json["Regrinding Rate"] = {
            "value": match.group(),
            "y_value": None
        }

def read_dates(word,page,ocr,get_REV_PaNo_PaName):
    bbox = (word["x0"],word["top"],word["x0"] + 240,page.height)
    cropped = page.crop(bbox)
    image = cropped.to_image(resolution=150)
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

    # print("3. ",output_json2) 

#  Đọc cho các Category có bảng Gear
def read_gear_info(word,page,ocr,output_json3,polygon_to_bbox):
    bbox0 = [word["x0"]-10,word["top"]-90,word["x1"]+130,word["top"]-65]
    cropped = page.crop(bbox0)
    image0 = cropped.to_image(resolution=150)
    image0.save("table4.png")
    result0 = ocr.predict("table4.png")

    jp_pattern = re.compile(r'[\u3040-\u30FF\u4E00-\u9FFF]')
    for res in result0:
        raw = res.json["res"]
        texts = raw["rec_texts"]
        polys = raw["rec_polys"]
        for i,text in enumerate (texts):
            if jp_pattern.search(text):
                continue

            output_json3["TypeOfGear"] = {
                "value": text,
                "y_value": None
            }
            print(output_json3)

    bbox1 = [word["x0"]-20,word["top"]-90,word["x1"]+30,word["bottom"]+280]
    cropped = page.crop(bbox1)
    image1 = cropped.to_image(resolution=150)
    image1.save("table5.png")
    result1 = ocr.predict("table5.png")
    for res in result1:
        raw = res.json["res"]
        texts = raw["rec_texts"]
        polys = raw["rec_polys"]
        for i,text in enumerate (texts):
            match text:
                case 'TOOTH PROFILE':
                    output_json3[text] = {
                        "value": None,
                        "y_value": polygon_to_bbox(polys[i])["y_min"]
                    }
                case 'REF, PITCH DIA.':
                    output_json3[text] = {
                        "value": None,
                        "y_value": polygon_to_bbox(polys[i])["y_min"]
                    }
                case 'R. OF ROOT OF T.':
                    output_json3[text] = {
                        "value": None,
                        "y_value": polygon_to_bbox(polys[i])["y_min"]
                    }
                case 'T-T COMP. DEV.':
                    output_json3[text] = {
                        "value": None,
                        "y_value": polygon_to_bbox(polys[i])["y_min"]
                    }
                case 'TOTAL COMP. DEV.':
                    output_json3[text] = {
                        "value": None,
                        "y_value": polygon_to_bbox(polys[i])["y_min"]
                    }                          

    bbox2 = [word["x1"]+30,word["top"]-90,word["x1"]+110,word["bottom"]+280]
    cropped = page.crop(bbox2)
    image2 = cropped.to_image(resolution=150)
    image2.save("table6.png")
    result2 = ocr.predict("table6.png")

    value_items = []
    for res in result2:
        raw = res.json["res"]
        texts = raw["rec_texts"]
        polys = raw["rec_polys"]
        for i,text in enumerate (texts):
            if text == 'CLS': continue
            value_items.append({
                'text': text,
                'y_value': polygon_to_bbox(polys[i])["y_min"]
            })

    # print(value_items)

    for item in value_items:
        value_txt = item["text"]
        value_center_y = item["y_value"]

        for key_text,key_info in output_json3.items():
            key_center_y = key_info["y_value"]
            if(key_center_y is None): continue
            if(abs(key_center_y - value_center_y) < 50):
                if(key_text == "R. OF ROOT OF T."):
                    if output_json3[key_text]["value"] is None:
                        output_json3[key_text]["value"] = []
                    output_json3[key_text]["value"].append(value_txt)
                    continue

                output_json3[key_text]["value"] = value_txt 

    print(output_json3)

def read_washing_and_plating(word,page,ocr,output_json4,polygon_to_bbox):
    bbox = (word["x0"],word["top"],word["x1"] + 50,word["top"] + 70)
    cropped = page.crop(bbox)
    image = cropped.to_image(resolution=150)
    image.save("table7.png")