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

    def _load_model(self):
        print("Loading YOLOv5 model...")
        model = torch.hub.load('ultralytics/yolov5', 'custom', path=self.model_path, force_reload=True)
        print("Model loaded successfully!")
        return model

    def rapidfuzz_time(self, raw_usetime):
        data = pd.read_csv(self.time_csv_path)
        choices = data["\u7528\u6cd5\u7528\u91cf"].astype(str).tolist()
        best_match = process.extractOne(raw_usetime, choices)
        return best_match[0]

    def rapidfuzz_name(self, raw_drugname):
        data = pd.read_csv(self.name_csv_path)
        choices = data["\u82f1\u6587\u54c1\u540d"].astype(str).tolist()
        best_match = process.extractOne(raw_drugname, choices)
        return best_match[0] if best_match[1] > 60.0 else "\u8b80\u53d6\u6e96\u78ba\u7387\u4f4e"

    def process_image(self, image_path):
        image = Image.open(image_path)
        image = ImageOps.exif_transpose(image)
        img_width, img_height = image.size
        image.show()

        print("Running YOLOv5 inference...")
        results = self.model(image_path)
        detections = results.pandas().xyxy[0]

        dic_result = {"\u7528\u85e5\u6642\u9593": "", "\u85e5\u540d": ""}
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
            elif obj_class == 1:  # 藥名
                ocr_result = self.rapidfuzz_name(ocr_result)

            result_path = os.path.join(self.output_dir, f"result{count}.txt")
            with open(result_path, 'w') as file:
                file.write(ocr_result)

            if obj_class == 0:
                dic_result["\u7528\u85e5\u6642\u9593"] = ocr_result
            elif obj_class == 1:
                dic_result["\u85e5\u540d"] = ocr_result

            count += 1

        output_csv = os.path.join(self.output_dir, "result.csv")
        df = pd.DataFrame([dic_result])
        df["\u7528\u85e5\u6642\u9593"] = df["\u7528\u85e5\u6642\u9593"].replace("\n", " ", regex=True)
        df["\u85e5\u540d"] = df["\u85e5\u540d"].replace("\n", " ", regex=True)
        df.to_csv(output_csv, index=False, encoding="utf-8-sig")
        print("Results saved to CSV.")
        print(dic_result)