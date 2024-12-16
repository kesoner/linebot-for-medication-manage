from PIL import Image, ImageOps
import pytesseract
import os
import pandas as pd
import torch  # 用於載入 YOLOv5 模型
from rapidfuzz import process
import pathlib
pathlib.PosixPath = pathlib.WindowsPath


# 初始化路徑設定
image_path = r"C:\Users\max00\OneDrive\桌面\LINEBOT專題\datasets\ver1.0\images\02.JPG"
output_dir = r"C:\Users\max00\OneDrive\桌面\LINEBOT專題\datasets\ver1.0\results"
model_path = "C:\\Users\\max00\\OneDrive\\桌面\\LINEBOT專題\\yolov5\\runs\\train\\exp5\\weights\\best.pt" 
count = 1
dic_result = {"用藥時間": "", "藥名": ""}

# 加載 YOLOv5 模型
print("Loading YOLOv5 model...")
model = torch.hub.load('ultralytics/yolov5', 'custom', path=model_path, force_reload=True)
print("Model loaded successfully!")

# 讀取圖片
image = Image.open(image_path)
image = ImageOps.exif_transpose(image)
img_width, img_height = image.size
image.show()

# 標準化 rapidfuzz 功能
def rapidfuzz_time(raw_usetime):
    file_path = r"C:\Users\max00\OneDrive\桌面\LINEBOT專題\fuzzySearchSample_usetime.csv"
    data = pd.read_csv(file_path)
    choices = data["\u7528\u6cd5\u7528\u91cf"].astype(str).tolist()
    best_match = process.extractOne(raw_usetime, choices)
    return best_match[0]

def rapidfuzz_name(raw_drugname):
    file_path = r"C:\Users\max00\OneDrive\桌面\LINEBOT專題\fuzzySearchSample.csv"
    data = pd.read_csv(file_path)
    choices = data["\u82f1\u6587\u54c1\u540d"].astype(str).tolist()
    best_match = process.extractOne(raw_drugname, choices)
    if best_match[1] > 60.0:
        return best_match[0]
    else:
        return "\u8b80\u53d6\u6e96\u78ba\u7387\u4f4e"

# 執行 YOLOv5 模型預測以獲取識別結果
print("Running YOLOv5 inference...")
results = model(image_path)
detections = results.pandas().xyxy[0]  # 取得預測結果
print("Detections:")
print(detections) 

# 處理每個預測結果
for _, detection in detections.iterrows():
    obj_class = int(detection['class'])  # 類別 ID
    xmin = int(detection['xmin'])
    ymin = int(detection['ymin'])
    xmax = int(detection['xmax'])
    ymax = int(detection['ymax'])

    # 補正識別的物件區域
    cropped_img_path = os.path.join(output_dir, f"croppedimg{count}.png")
    cropped_img = image.crop((xmin, ymin, xmax, ymax))
    cropped_img.save(cropped_img_path)

    # OCR 讀取文字
    ocr_result = pytesseract.image_to_string(cropped_img, lang="chi_tra+eng")
    print(f"OCR Result for Object {count}: {ocr_result}")

    # 執行標準化運算
    if obj_class == 0:  # 用藥時間
        ocr_result = rapidfuzz_time(ocr_result)
    elif obj_class == 1:  # 藥名
        ocr_result = rapidfuzz_name(ocr_result)

    # 寫入結果檔
    result_path = os.path.join(output_dir, f"result{count}.txt")
    with open(result_path, 'w') as file:
        file.write(ocr_result)

    # 導出至資料集
    if obj_class == 0:
        dic_result["\u7528\u85e5\u6642\u9593"] = ocr_result
    elif obj_class == 1:
        dic_result["\u85e5\u540d"] = ocr_result

    count += 1

# 導出 CSV
print("Saving results to CSV...")
df = pd.DataFrame([dic_result])
df["\u7528\u85e5\u6642\u9593"] = df["\u7528\u85e5\u6642\u9593"].replace("\n", " ", regex=True)
df["\u85e5\u540d"] = df["\u85e5\u540d"].replace("\n", " ", regex=True)
output_csv = os.path.join(output_dir, "result.csv")
df.to_csv(output_csv, index=False, encoding="utf-8-sig")
print(dic_result)
