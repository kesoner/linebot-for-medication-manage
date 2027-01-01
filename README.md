# linebot-for-medication-manage

用 LINE Bot 管理用藥：使用者拍下藥袋照片，系統用 YOLOv5 找出文字區塊、Tesseract OCR 辨識，再用 rapidfuzz 模糊比對藥名與服用時間，並透過 openFDA 查詢藥品資訊、設定服藥提醒。

## 檔案

| 檔案 | 用途 |
| --- | --- |
| `line bot 2.1.py` | LINE Webhook 主程式（Flask） |
| `medication_timer.py` | 服藥提醒排程 |
| `ocr_module.py`、`yolov5withOCR.py`、`ocr.py` | 藥袋圖片辨識 |
| `open_fda.py` | 查詢 openFDA 藥品資料 |
| `best.pt` | YOLOv5 模型權重 |
| `fuzzySearchSample*.csv` | 模糊比對用的藥名與用法資料 |
| `line_bot_richmaue.ipynb` | Rich menu 設定筆記本 |

## 下載大型檔案

`best.pt` 和 `fuzzySearchSample*.csv` 用 Git LFS 存放。clone 前先安裝 [Git LFS](https://git-lfs.com)，或在 clone 後執行：

```sh
git lfs pull
```

## 設定

LINE 的金鑰改由環境變數提供，不要寫進程式碼：

```sh
export LINE_CHANNEL_ACCESS_TOKEN=你的 channel access token
export LINE_CHANNEL_SECRET=你的 channel secret
```

可參考 `.env.example`。
