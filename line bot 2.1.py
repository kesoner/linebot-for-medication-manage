from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage, PostbackEvent, ImageMessage, TemplateSendMessage, ButtonsTemplate, PostbackAction
import os


app = Flask(__name__)

line_bot_api = LineBotApi('t/3COVlX6v2rMaEDdtSMMR3/THzfuoeU/QF0Tmz5AqZ1OgjduAao1g1e7XnfcGi53Tk2+3jgL1SdnJKu7veUWwnCao3OjmjPTaRA24qRDDhmwP/3d28vH4NVeqjA1udHsMtSfI3hJXBQ9OsEdOdCPAdB04t89/1O/w1cDnyilFU=')
handler = WebhookHandler('d43488e2af3ff6e34e91afe49f2c500d')

save_path = "D:\line bot\image"

# 接收 LINE Webhook 請求
@app.route("/", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

# 處理收到的訊息事件
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    # 回覆訊息
    if event.message.text == '查詢':
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text='請點選以下按鈕進行操作')
        )
    elif event.message.text == '取得連結':
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text='這是您要的連結：https://example.com')
        )

# 處理收到的Postback事件
@handler.add(PostbackEvent)
def handle_postback(event):
    data = event.postback.data
    match data: 
        case "action=scearch":
            line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text="您點選了搜尋按鈕")
            )
        case "action=MedicationList":
            line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text="您點選了藥單list按鈕")
            )
      
# 處理收到的圖片訊息事件
@handler.add(MessageEvent, message=ImageMessage)
def handle_image(event):
    # 取得圖片內容
    image_content = line_bot_api.get_message_content(event.message.id)
    
    # 設定圖片儲存路徑
    file_name = f"{event.message.id}.jpg"
    file_path = os.path.join(save_path, file_name)
    with open(file_path, 'wb') as f:
        for chunk in image_content.iter_content():
            f.write(chunk)
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text="OK")
    )



# 啟動 Flask 應用
if __name__ == "__main__":
    app.run(port=3000)