import requests

  #設置 limit 為 1 以獲取單筆資料

def fda(drug_name):
    url = f"https://api.fda.gov/drug/label.json?search=openfda.generic_name:{drug_name}"
    try:
        # 發送 GET 請求
        response = requests.get(url)
        response.raise_for_status()  # 如果發生錯誤，會拋出異常

        # 將返回的 JSON 解析成字典
        data = response.json()

        # 解析資料中的關鍵資訊
        results = data.get('results')[0]
        if results:
            # 獲取藥物名稱與相關資訊
                return (f"藥名: {results.get('openfda', {}).get('generic_name',['N/A'])[0]}\n"
                f"用途: {results.get('purpose', 'N/A')[0]}\n"
                f"活性成分: {results.get('active_ingredients', 'N/A')}\n"
                f"警告: {results.get('warnings', ['N/A'])}\n")
            
        else:
            return ("未找到任何藥物資訊。")
            

    except requests.exceptions.RequestException:
        return ("未找到相關藥物資訊。")

