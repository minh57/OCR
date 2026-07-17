import numpy as np
import matplotlib.pyplot as plt

# Tạo ảnh nhị phân nhỏ 5x5
image = np.array([
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0],
    [0, 0, 1, 0, 0]
], dtype=np.uint8)

# Kernel 3x3 toàn số 1
kernel = np.ones((3, 3), dtype=np.uint8)

# Hàm dilation thủ công (để bạn hiểu rõ)
def dilate_manual(img, ker):
    # Kích thước ảnh và kernel
    img_h, img_w = img.shape
    ker_h, ker_w = ker.shape
    # Ảnh kết quả (ban đầu toàn 0)
    output = np.zeros_like(img)
    # Xác định anchor point (mặc định là giữa kernel)
    anchor = (ker_h // 2, ker_w // 2)
    
    # Quét kernel qua từng điểm ảnh
    for i in range(anchor[0], img_h - ker_h + anchor[0] + 1):
        for j in range(anchor[1], img_w - ker_w + anchor[1] + 1):
            # Vùng ảnh dưới kernel
            region = img[i - anchor[0] : i - anchor[0] + ker_h,
                         j - anchor[1] : j - anchor[1] + ker_w]
            # Nếu có ít nhất một vị trí mà kernel=1 VÀ ảnh=1
            if np.any( (region == 1) & (ker == 1) ):
                output[i, j] = 1
    return output

# Thực hiện dilation
dilated = dilate_manual(image, kernel)

# In ra ma trận để so sánh
print("Ảnh gốc:")
print(image)
print("\nKernel:")
print(kernel)
print("\nẢnh sau dilation:")
print(dilated)

# Hiển thị bằng ảnh (để nhìn trực quan)
fig, axes = plt.subplots(1, 2, figsize=(6, 3))
axes[0].imshow(image, cmap='gray', vmin=0, vmax=1)
axes[0].set_title('Ảnh gốc')
axes[0].axis('off')
axes[1].imshow(dilated, cmap='gray', vmin=0, vmax=1)
axes[1].set_title('Ảnh sau dilation')
axes[1].axis('off')
plt.show()