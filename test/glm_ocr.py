# from PIL import Image # Để python có thể đọc được ảnh
# import numpy as np
# import torch


# # Đọc ảnh và convert ảnh sang dạng RGB vì OCR thích đọc dạng ảnh RGB
# image = Image.open("table2.png")
# image = image.convert("RGB")
# print(image.size)
# print(image.mode)

# # 2. Resize ảnh

# image = image.resize((1024,1024))
# print("Image Size: ",image.size)


# # 3. Chuyển ảnh thành numpy array
# arr = np.array(image)

# # 4. Normalize pixel từ 0-255 về 0-1
# arr = arr / 255
# print(arr)

# # 5. Chuyển numpy arr thành torch tensor 
# tensor = torch.tensor(arr, dtype = torch.float32)
# print(tensor.shape)

import os
import torch
from transformers import AutoProcessor, GlmOcrForConditionalGeneration


model_id = "zai-org/GLM-OCR"
image_path = os.path.abspath("table2.png")

# 1. Load processor
processor = AutoProcessor.from_pretrained(
    model_id,
    trust_remote_code=True
)

# 2. Load model
model = GlmOcrForConditionalGeneration.from_pretrained(
    model_id,
    device_map="auto",
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    trust_remote_code=True
)

model.eval()

# 3. Tạo message gồm ảnh + câu lệnh OCR
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "url": "file://" + image_path
            },
            {
                "type": "text",
                "text": "Text Recognition:"
            }
        ],
    }
]

# 4. Processor biến ảnh + prompt thành tensor input cho model
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt",
)

# 5. Đưa input sang device của model
inputs = inputs.to(model.device)

# 6. Nhét vào model
with torch.no_grad():
    output = model.generate(
        **inputs,
        max_new_tokens=1024
    )

# 7. Decode token thành text
result = processor.decode(
    output[0],
    skip_special_tokens=True
)

print(result)