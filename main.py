from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.models import MessageEvent, TextMessage, TextSendMessage, QuickReply, QuickReplyButton, MessageAction
import os
import random

app = Flask(__name__)

# 環境變數
CHANNEL_ACCESS_TOKEN = os.environ.get('LINE_CHANNEL_ACCESS_TOKEN', '')
CHANNEL_SECRET = os.environ.get('LINE_CHANNEL_SECRET', '')

line_bot_api = LineBotApi(CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(CHANNEL_SECRET)

# 食物資料
food_data = {
    'chinese': ['炒飯', '牛肉麵', '滷肉飯', '水煎包', '鍋貼', '蚵仔煎'],
    'japanese': ['壽司', '拉麵', '咖哩飯', '烤魚', '天婦羅', '生魚片'],
    'western': ['義大利麵', '披薩', '漢堡', '牛排', '沙拉', '三明治'],
    'fast': ['麥當勞', '肯德基', '摩斯漢堡', 'SUBWAY', '必勝客'],
    'snack': ['臭豆腐', '珍珠奶茶', '雞排', '豆花', '挫冰']
}

@app.route("/")
def index():
    return "LINE Random Decider Bot is running!"

@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except Exception as e:
        print(f"Error: {e}")
        abort(400)
    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_text = event.message.text.strip()
    reply_text = ""

    # 擲銅板
    if user_text == "🪙 擲銅板" or user_text == "擲銅板":
        result = "👑 正面！" if random.random() > 0.5 else "🪙 反面！"
        reply_text = result
    
    # 隨機抽籤
    elif user_text.startswith("抽 ") or user_text.startswith("抽籤 "):
        options = user_text.replace("抽 ", "").replace("抽籤 ", "").split("/")
        if len(options) >= 2:
            reply_text = f"🎲 選中：{random.choice(options)}"
        else:
            reply_text = "請用 / 分隔選項，例如：抽 火鍋/壽司/披薩"
    
    # 今天吃什麼
    elif user_text == "🍽 今天吃什麼" or user_text == "今天吃什麼":
        all_foods = []
        for foods in food_data.values():
            all_foods.extend(foods)
        reply_text = f"🍽 今天吃：{random.choice(all_foods)}"
    
    # 中式
    elif user_text == "🍜 中式":
        reply_text = f"🍜 今天吃：{random.choice(food_data['chinese'])}"
    
    # 日式
    elif user_text == "🍣 日式":
        reply_text = f"🍣 今天吃：{random.choice(food_data['japanese'])}"
    
    # 西式
    elif user_text == "🍕 西式":
        reply_text = f"🍕 今天吃：{random.choice(food_data['western'])}"
    
    # 速食
    elif user_text == "🍔 速食":
        reply_text = f"🍔 今天吃：{random.choice(food_data['fast'])}"
    
    # 說明
    elif user_text in ["說明", "help", "Help", "使用說明"]:
        reply_text = """🎯 隨機決策助手

🪙 擲銅板 - 擲一枚銅板
🎲 抽 [選項1/選項2/...] - 隨機抽籤
🍽 今天吃什麼 - 隨機選食物
🍜 中式 - 隨機選中式料理
🍣 日式 - 隨機選日式料理  
🍕 西式 - 隨機選西式料理
🍔 速食 - 隨機選速食"""
    
    # 預設選單
    else:
        quick_reply = QuickReply(items=[
            QuickReplyButton(action=MessageAction(label="🪙 擲銅板", text="🪙 擲銅板")),
            QuickReplyButton(action=MessageAction(label="🎲 抽籤", text="抽 A/B/C")),
            QuickReplyButton(action=MessageAction(label="🍽 今天吃什麼", text="🍽 今天吃什麼")),
            QuickReplyButton(action=MessageAction(label="🍜 中式", text="🍜 中式")),
            QuickReplyButton(action=MessageAction(label="🍣 日式", text="🍣 日式")),
            QuickReplyButton(action=MessageAction(label="🍕 西式", text="🍕 西式")),
            QuickReplyButton(action=MessageAction(label="🍔 速食", text="🍔 速食")),
            QuickReplyButton(action=MessageAction(label="📖 說明", text="說明")),
        ])
        reply_text = """🎯 嗨！我是隨機決策助手！

請選擇功能或輸入指令：
• 🪙 擲銅板
• 抽 [選項1/選項2] 
• 🍽 今天吃什麼
• 🍜/🍣/🍕/🍔 特定類型食物
• 說明 查看完整功能"""

        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=reply_text, quick_reply=quick_reply)
        )
        return

    if reply_text:
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=reply_text)
        )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
