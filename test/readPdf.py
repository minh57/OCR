import pdfplumber
import pandas as pd

# settings = {
#     "vertical_strategy": "lines",
#     "horizontal_strategy": "lines",
#     "snap_tolerance": 3,
#     "join_tolerance": 3,
#     "intersection_tolerance": 5,
# }

# with pdfplumber.open("chatbot/InputFile/QX1-6174-000N301017N201.pdf") as pdf:
#     # Iterate through each page in the PDF
#     for page in pdf.pages:
#         # File debug để xem hiện tại thư viện đang nhận diện bảng thế nào
#         page = pdf.pages[0]
#         im = page.to_image(resolution=150)
#         im.debug_tablefinder(table_settings=settings)
#         im.save("debug_page.png")

        
#         page = pdf.pages[0]
#         text = page.extract_text()
#         print(text)

pdf_path = "chatbot/InputFile/QC5-6596-000N301011N201.pdf"

with pdfplumber.open(pdf_path) as pdf:
    page = pdf.pages[0]
    
    pdfWidth = page.width
    pdfHeight = page.height

    words = page.extract_words()

    filtered_words = [
        word for word in words
        if word["upright"] == True and word["direction"] == "ltr"
    ]

    print("-" , len(filtered_words))
    
    bbox = []

    for word in filtered_words:
        # First table
        if(word["text"] == "DATE"):
            bbox = (word["x0"],word["top"],page.width,page.height)
            cropped = page.crop(bbox)
            image = cropped.to_image(resolution=300)
            image.save("table1.png")

        # Second table
        if(word["text"] == "MANUFCTRER" or word["text"] == "MTRL"):
            print(word["text"])
            bbox = [word["x0"],word["top"]-20,word["x0"] + 60,pdfHeight]
            cropped = page.crop(bbox)
            image = cropped.to_image(resolution=300)
            image.save("table2.png")


