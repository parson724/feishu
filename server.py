from flask import Flask, request, jsonify
import os
import time

app = Flask(__name__)

# 飞书配置
FEISHU_APP_SECRET = os.environ.get('FEISHU_APP_SECRET', '')  # 可以在环境变量设置

@app.route('/feishu/callback', methods=['GET', 'POST'])
def feishu_callback():
    """处理飞书回调"""
    
    # GET 请求：事件订阅的挑战验证
    if request.method == 'GET':
        challenge = request.args.get('challenge')
        return challenge
    
    # POST 请求：接收消息
    if request.method == 'POST':
        data = request.json
        
        print(f"\n{'='*50}")
        print(f"🤖 收到飞书消息:")
        print(f"发送者: {data.get('sender', {})}")
        print(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 检查是否是消息
        event_type = data.get('event_type')
        
        if event_type == 'im.message.receive_v1':
            msg_data = data['event']
            sender_id = msg_data['sender']['sender_id']['open_id']
            message_type = msg_data['message'].get('message_type')
            content = msg_data['message'].get('content', {})
            
            print(f"消息类型: {message_type}")
            print(f"原始内容: {content}")
            
            # 判断是否需要回复
            response_text = handle_message(content)
            if response_text:
                reply_message(response_text, msg_data['message']['message_id'], sender_id)
                print(f"✅ 已回复：{response_text}")
        
        return '{"result": "ok"}'

def handle_message(content):
    """处理收到的消息，决定回复什么"""
    
    # 如果是文本消息
    if isinstance(content, dict) and 'text' in content:
        text = content['text']
        print(f"🗣️ 有人说话：{text}")
        
        # 检测是否叫"虎哥"或提到相关关键词
        if '虎哥' in text or '虎小弟' in text or '测试' in text:
            return "👋 我在呢！随时听候差遣~"
        
        # 检测是否在叫人
        if '@王守英' in text or '王守英' in text:
            return "👀 王守英同学，要乖哦～"
        
        # 默认回复
        if any(word in text for word in ['你好', 'hello', 'hi', '在吗']):
            return "✨ 我在！有什么需要帮忙的吗？"
        
        return f"收到你的消息：{text}"
    
    return None

def reply_message(text, message_id, sender_open_id):
    """调用飞书 API 回复消息"""
    import requests
    
    url = "https://open.feishu.cn/open-apis/im/v1/messages"
    params = {"receive_id_type": "open_id"}
    headers = {
        "Authorization": f"Bearer YOUR_ACCESS_TOKEN",
        "Content-Type": "application/json"
    }
    payload = {
        "receive_id": sender_open_id,
        "msg_type": "text",
        "content": {"text": text}
    }
    
    try:
        response = requests.post(url, json=payload, params=params, headers=headers, timeout=10)
        result = response.json()
        print(f"📨 回复结果：{result}")
    except Exception as e:
        print(f"❌ 回复失败：{e}")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
