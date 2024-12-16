from PIL import Image, ImageOps
import pytesseract
import os
import pandas as pd
import torch
from rapidfuzz import process
import pathlib

# 解決 Pathlib 在 Windows 上的兼容性問題
pathlib.PosixPath = pathlib.WindowsPath

class OCRProcessor:
    def __init__(self, model_path, output_dir, time_csv_path, name_csv_path):
        self.model_path = model_path
        self.output_dir = output_dir
        self.time_csv_path = time_csv_path
        self.name_csv_path = name_csv_path
        self.model = self._load_model()
        
    #載入yolov5模型
    def _load_model(self):
        print("Loading YOLOv5 model...")
        model = torch.hub.load('ultralytics/yolov5', 'custom', path=self.model_path, force_reload=True)
        print("Model loaded successfully!")
        return model
        
    #模糊搜尋"用藥時間"
    def rapidfuzz_time(self, raw_usetime):
        data = pd.read_csv(self.time_csv_path)
        choices = data["用法用量"].astype(str).tolist()
        best_match = process.extractOne(raw_usetime, choices)
        return best_match[0]
        
    #模糊搜尋"藥名"
    def rapidfuzz_name(self, raw_drugname):
        data = pd.read_csv(self.name_csv_path)
        choices = data["英文品名"].astype(str).tolist()
        best_match = process.extractOne(raw_drugname, choices)
        return best_match[0]

    #根據讀取的不同結果回傳對應的服藥時間
    def convert_time(self, raw_time):
        if raw_time == "早飯後":
            return "8:00"
        elif raw_time == "午飯後":
            return "12:00"
        elif raw_time == "晚飯後":
            return "18:00"
        else:
            return raw_time  

    #實際使用方法()
    def process_image(self, image_path):
        image = Image.open(image_path)
        image = ImageOps.exif_transpose(image)
        img_width, img_height = image.size
        image.show()

        print("Running YOLOv5 inference...")
        results = self.model(image_path)
        detections = results.pandas().xyxy[0]

        dic_result = {"用藥時間": "", "藥名": ""}
        count = 1

        for _, detection in detections.iterrows():
            obj_class = int(detection['class'])
            xmin, ymin, xmax, ymax = map(int, [detection['xmin'], detection['ymin'], detection['xmax'], detection['ymax']])

            cropped_img_path = os.path.join(self.output_dir, f"croppedimg{count}.png")
            cropped_img = image.crop((xmin, ymin, xmax, ymax))
            cropped_img.save(cropped_img_path)

            ocr_result = pytesseract.image_to_string(cropped_img, lang="chi_tra+eng")
            print(f"OCR Result for Object {count}: {ocr_result}")

            if obj_class == 0:  # 用藥時間
                ocr_result = self.rapidfuzz_time(ocr_result)
                ocr_result = self.convert_time(ocr_result)
            elif obj_class == 1:  # 藥名
                ocr_result = self.rapidfuzz_name(ocr_result)

            result_path = os.path.join(self.output_dir, f"result{count}.txt")
            with open(result_path, 'w') as file:
                file.write(ocr_result)
            if obj_class == 0:
                dic_result["用藥時間"] = ocr_result
            elif obj_class == 1:
                dic_result["藥名"] = ocr_result

            count += 1
            
        #將讀取結果存取成csv檔案(不需要可以註解掉)
        output_csv = os.path.join(self.output_dir, "result.csv")
        df = pd.DataFrame([dic_result])
        df["用藥時間"] = df["用藥時間"].replace("\n", " ", regex=True)
        df["藥名"] = df["藥名"].replace("\n", " ", regex=True)
        df.to_csv(output_csv, index=False, encoding="utf-8-sig")
        print("Results saved to CSV.")
        print(dic_result)
