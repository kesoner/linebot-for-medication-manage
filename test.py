from ocr_module import OCRProcessor


ocr_processor = OCRProcessor(
    model_path="C:\\Users\\max00\\OneDrive\\桌面\\LINEBOT專題\\yolov5\\runs\\train\\exp5\\weights\\best.pt",
    output_dir="C:\\Users\\max00\\OneDrive\\桌面\\LINEBOT專題\\datasets\\ver1.0\\results",
    time_csv_path="C:\\Users\\max00\\OneDrive\\桌面\\LINEBOT專題\\fuzzySearchSample_usetime.csv",
    name_csv_path="C:\\Users\\max00\\OneDrive\\桌面\\LINEBOT專題\\fuzzySearchSample.csv"
)

ocr_processor.process_image("C:\\Users\\max00\\OneDrive\\桌面\\LINEBOT專題\\datasets\\ver1.0\\images\\02.JPG")
