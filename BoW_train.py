import re
import pickle
import jieba
from sklearn.feature_extraction.text import CountVectorizer

# 停用词
stopwords = {"的", "了", "是", "我", "想", "要", "一下", "吧", "啊", "吗", "呢", "帮"}

def tokenize(text):
    text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', '', text)
    text = text.lower()
    words = jieba.lcut(text)
    words = [w.strip() for w in words if w.strip() and w not in stopwords]
    return " ".join(words)

commands = {
    "check_time": [
        "现在几点", "几点了", "告诉我时间", "what time is it", "当前时间"
    ],
    "open_light": [
        "开灯", "灯"
    ],
    "open_flashlight": [
        "打开闪光灯", "闪光灯", "把闪光灯打开", "开闪光灯"
    ],
    "off_light": [
        "关灯", "把灯关上", "关上灯", "关掉灯", "把灯关掉"
    ],
    "open_fan": [
        "打开风扇", "把风扇打开", "开风扇", "风扇"
    ],
    "off_fan": [
        "关风扇", "把风扇关上", "关上风扇", "关掉风扇", "把风扇关掉"
    ],
    "open_or_launch": [
        "打开", "登录", "打开网站", "打开音乐", "打开deepseek", "打开网易云", "打开微信", "打开飞书"
    ],
    "cam_recognize": [
        "目标识别", "摄像头里有什么", "睁开眼睛看看", "看看摄像头", "打开摄像头看看"
    ],
    "get_chat_mode": [
        "查询对话模式", "当前对话模式", "现在是什么对话模式", "告诉我现在的对话模式"
    ],
    "change_chat_mode": [
        "切换对话模式", "换一个对话模式", "改变对话模式"
    ],
    "find_folder": [
        "查找文件夹", "帮我找文件夹"
    ],
    "visibility_regulate": [
        "透明度", "调节透明度", "调节窗口透明度", "更改窗口透明度", "改变透明度", "设置窗口透明度", "设置透明度"
    ],
    "hide_window": [
        "退出", "再见", "退下", "拜拜"
    ],
    "quit": [
        "关机"
    ],
    "audio_input_mode": [
        "切换为语音输入", "使用语音输入", "切换到语音输入", "改为语音输入"
    ],
    "keyboard_input_mode": [
        "切换为键盘输入", "使用键盘输入", "切换到键盘输入", "改为键盘输入"
    ]
}

corpus_raw = []
labels = []
for cmd, samples in commands.items():
    corpus_raw.extend(samples)
    labels.extend([cmd] * len(samples))

corpus_tokenized = [tokenize(doc) for doc in corpus_raw]

vectorizer = CountVectorizer(binary=True)
X = vectorizer.fit_transform(corpus_tokenized)

with open("model/BoW/vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)
with open("model/BoW/X.pkl", "wb") as f:
    pickle.dump(X, f)
with open("model/BoW/labels.pkl", "wb") as f:
    pickle.dump(labels, f)

print("训练完成！模型已保存。")