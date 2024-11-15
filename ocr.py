from PIL import Image, ImageFilter
import pytesseract
import os
import pandas as pd


def ocr(image_path):   # 圖片檔案路徑
    txt_path = r"D:\line bot\text\test.txt"    # 標記檔案路徑
    output_dir = r"D:\line bot\dataset\result"          # 結果儲存目錄
    # 設定檔案路徑和初始化變數
    
    count = 1
    dic_result = {"用藥時間": "", "藥名": ""}  # 用於存放 OCR 解析結果的字典
    
    # 開啟圖片並取得圖片尺寸
    image = Image.open(image_path)
    img_width, img_height = image.size  # 獲取圖片的寬度與高度
    
    # 讀取標記檔案（YOLO 格式：每一行描述一個物件的座標）
    with open(txt_path, 'r') as file:
        for line in file:
            # 解析每一行，提取物件類別與中心點、寬度、高度
            parts = line.strip().split()
            obj_class = int(parts[0])  # 物件類別 (0 = 用藥時間, 1 = 藥名)
            x_center = float(parts[1]) * img_width
            y_center = float(parts[2]) * img_height
            width = float(parts[3]) * img_width
            height = float(parts[4]) * img_height
    
            # 計算邊界框位置
            xmin = int(x_center - width / 2)
            ymin = int(y_center - height / 2)
            xmax = int(x_center + width / 2)
            ymax = int(y_center + height / 2)
    
            # 擷取圖片中目標區域，並儲存為新檔案
            cropped_img_path = os.path.join(output_dir, f"croppedimg{count}.png")
            cropped_img = image.crop((xmin, ymin, xmax, ymax))
            cropped_img.save(cropped_img_path)
            
            # OCR (光學字元辨識) 來解析擷取的圖片區域
            ocr_result = pytesseract.image_to_string(cropped_img, lang="chi_tra+eng")
    
            # 將 OCR 結果寫入文字檔
            result_path = os.path.join(output_dir, f"result{count}.txt")
            with open(result_path, 'w') as result_file:
                result_file.write(ocr_result)
            
            # 根據物件類別儲存至字典
            if obj_class == 0:
                dic_result["用藥時間"] = ocr_result
            elif obj_class == 1:
                dic_result["藥名"] = ocr_result
            
            # 計數器遞增，用於命名擷取的圖片和文字檔
            count += 1
    
    # 將字典內容轉換為 DataFrame，並去除換行符號
    df = pd.DataFrame([dic_result])
    df["用藥時間"] = df["用藥時間"].replace("\n", " ", regex=True)
    df["藥名"] = df["藥名"].replace("\n", " ", regex=True)
    
    # 輸出結果字典
    return dic_result
ocr("D:\line bot\image\藥物選單.png")