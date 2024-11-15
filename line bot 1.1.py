from flask import Flask
app = (Flask(__name__))

import open_fda
from flask import request,abort
from linebot import LineBotApi,WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent,TextMessage,TextSendMessage

line_bot_api = LineBotApi('')
handler = WebhookHandler('')

@app.route('/',methods=['POST'])
def callback(): #記得在網址列後加入/callback
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    try:
        handler.handle(body,signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'    
@handler.add(MessageEvent,message=TextMessage)
def handle_message(event):
    result = open_fda.send_info(event.message.text)
    line_bot_api.reply_message(event.reply_token,TextSendMessage(text=result))    

if __name__ == "__main__":
    app.run()