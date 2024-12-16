import threading
import time
from datetime import datetime
from linebot import LineBotApi
from linebot.models import TextSendMessage,QuickReply, QuickReplyButton, MessageAction,PostbackAction,TemplateSendMessage,CarouselTemplate,CarouselColumn
from datetime import datetime

line_bot_api = LineBotApi('t/3COVlX6v2rMaEDdtSMMR3/THzfuoeU/QF0Tmz5AqZ1OgjduAao1g1e7XnfcGi53Tk2+3jgL1SdnJKu7veUWwnCao3OjmjPTaRA24qRDDhmwP/3d28vH4NVeqjA1udHsMtSfI3hJXBQ9OsEdOdCPAdB04t89/1O/w1cDnyilFU=')  # 替換為您的 Channel Access Token

reminders = {}
# 設置提醒函式
def set_reminder(user_id, label, reminder_time,):
    # 取得今天的日期
    today_date = datetime.now().strftime("%Y-%m-%d")
    reminder_time = datetime.strptime(f"{today_date} {reminder_time}", "%Y-%m-%d %H:%M")

    # 儲存提醒資料
    reminders[user_id] = {label: reminder_time}

    # 創建背景線程
    threading.Thread(target=reminder_task, args=(user_id,label), daemon=True).start()

    print(f"提醒已設置：用戶：{user_id}，時間：{reminder_time}，標籤：{label}")

# 背景提醒任務
def reminder_task(user,label):
    while True:
        if user in reminders:
            reminder = reminders[user]
            reminder_time = reminder[label]
            
            # 檢查是否到達提醒時間
            now = datetime.now()
            if now >= reminder_time:
                # 發送提醒訊息
                quick_reply_message = TextSendMessage(
                    text=f"提醒：該是時候服用{label}了！",
                    quick_reply=QuickReply(
                        items=[
                QuickReplyButton(action=PostbackAction(label="確認", text="確認",data=f"mod=confirm&id={user}&drug={label}")),
                QuickReplyButton(action=PostbackAction(label="延後", text="延後",data=f"mod=skip&id={user}&drug={label}")),
                QuickReplyButton(action=PostbackAction(label="終止", text="終止",data=f"mod=end&id={user}&drug={label}")),
                ]
            )
        )
                line_bot_api.push_message(user,quick_reply_message)
                # 提醒已發送，刪除提醒資料
                del reminders[user][label]
                print(f"提醒已發送：用戶：{user}，時間：{now}，標籤：{label}")
                break
        
        time.sleep(30)  # 每30秒檢查一次

def show_reminder(user):
    if user in reminders:
        columns = []
        for label in reminders[user]:
            columns.append(
                CarouselColumn(
                title=label,
                text=f"時間：{reminders[user][label]}，標籤：{label}",
                actions=[
                    PostbackAction(
                        label='編輯',
                        data='data1'
                    ),
                    PostbackAction(
                        label = '刪除',
                        data = 'data2'
                    ),
                ]
            ))
        line_bot_api.push_message(user, TemplateSendMessage(
            alt_text='CarouselTemplate',
            template=CarouselTemplate(columns=columns)
        ))
        print([[i,reminders[user][i]] for i in reminders[user]])
    else : return 0
    
