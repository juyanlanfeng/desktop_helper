import customtkinter as ctk
from PIL import Image
import threading
import queue

from ultralytics import YOLO
import pvporcupine
import speech_recognition as sr
from funasr import AutoModel
import torch
import cv2
import pyaudio
from collections import Counter
import struct
import datetime
import webbrowser
import os
import pygame
import requests
import time
import tkinter.font as tkfont # 引入字体测量模块
import string
import subprocess
import serial
import serial.tools.list_ports
import pickle
import jieba
import re
from sklearn.metrics.pairwise import cosine_similarity

# 唤醒词相关设置
WAKE_UP_MODE = "keyboard" # keyboard/audio
ACCESS_KEY = "P8c5J5N5TJ2p6qxDBFmj9O0/zkcoSmyAnURWs/nymbcY0Dwd/+ulOA==" # pvporcupine密钥
KEYWORD_PATH = r"model/wake_up/你好雨枫_zh_windows_v4_0_0.ppn" # pvporcupine唤醒词
PORCUPINE_MODEL_PATH = r"model/wake_up/porcupine_params_zh.pv" # pvporcupine模型

# 目标识别相关设置
YOLO_MODEL_PATH=r"model/yolo/yolo11s.pt" # yolo模型路径

# 串口相关设置
USE_SERIAL = True # 是否启用串口

# 语音识别相关设置
TAKE_COMMAND_MODE = "keyboard" # keyboard/qwen/google
SOUND_RECOGNIZE_MODEL = r"model/modelscope/hub/models/iic/SenseVoiceSmall" # 语音识别模型路径
BOW_MODEL_PATH = r"model/BoW/" # BoW文件路径

# 语音合成相关设置
TTS_PY_EXE_PATH = r"D:/pythonproject/desktop_helper/model/GPT-SoVITS-v2pro-20250604-nvidia50/runtime/python.exe"  # 语音合成模型Python解释器路径
SCRIPT_FILE_PATH = r"D:/pythonproject/desktop_helper/model/GPT-SoVITS-v2pro-20250604-nvidia50/api.py" # 语音合成服务器启动脚本路径
CWD_PATH = r"D:/pythonproject/desktop_helper/model/GPT-SoVITS-v2pro-20250604-nvidia50"  # cwd参数用于设置子进程的工作目录，防止相对路径报错
TTS_API_URL = "http://127.0.0.1:9880"  # TTS服务器端口
TTS_REF_AUDIO_PATH = r"D:/pythonproject/desktop_helper/model/GPT-SoVITS-v2pro-20250604-nvidia50/output/slicer_opt/sample.mp3_0000000000_0000152000.wav"  # 参考音频地址
TTS_REF_TEXT = "你好，曼波。哈基米南北绿豆。正在打开VS code。"  # 参考音频的文本内容
TTS_REF_LANG = "zh" # 参考音频语言
TTS_GPT_MODEL_PATH = r"D:/pythonproject/desktop_helper/model/GPT-SoVITS-v2pro-20250604-nvidia50/GPT_weights_v2ProPlus/曼波-e15.ckpt" # 要替换的自定义GPT模型地址
TTS_SOVITS_MODEL_PATH = r"D:/pythonproject/desktop_helper/model/GPT-SoVITS-v2pro-20250604-nvidia50/SoVITS_weights_v2ProPlus/曼波_e8_s200.pth" # 要替换的自定义SoVITS模型地址

# 指令执行相关设置
apps = {
    'feishu': "D:\\Feishu\\Feishu.exe",
    '飞书': "D:\\Feishu\\Feishu.exe",
    'QQ': "D:\\QQ\\QQ.exe",
    'qq': "D:\\QQ\\QQ.exe",
    'vscode': "D:\\Microsoft VS Code\\Code.exe",
    'music': "D:\\CloudMusic\\cloudmusic.exe",
    '音乐': "D:\\CloudMusic\\cloudmusic.exe",
    '网易云': "D:\\CloudMusic\\cloudmusic.exe",
    'wechat': "D:\\weixin\\Weixin.exe",
    '微信': "D:\\weixin\\Weixin.exe",
    'keil': "D:\\keil5\\UV4\\UV4.exe",
    'pycharm' : "D:\\PyCharm Community Edition 2025.1.2\\bin\\pycharm64.exe",
    'pcl2' : "D:\\pcl2\\Plain Craft Launcher 2.exe",
    'uninstaller' : "D:\\IObit Uninstaller\\IObitUninstaler.exe",
    '卸载器' : "D:\\IObit Uninstaller\\IObitUninstaler.exe",
    'steampp' : "D:\\speed\\Steam++.exe",
    'steam++' : "D:\\speed\\Steam++.exe",
    'flclash' : "C:\\Program Files\\FlClash\\FlClash.exe",
    '梯子' : "C:\\Program Files\\FlClash\\FlClash.exe",
    'serial_helper' : "D:\\STM32入门教程资料\\工具软件\\串口助手\\串口助手 V1.1.exe",
    '串口助手' : "D:\\STM32入门教程资料\\工具软件\\串口助手\\串口助手 V1.1.exe",
    'davinci' : "D:\\Davinci\\Resolve.exe",
    '达芬奇' : "D:\\Davinci\\Resolve.exe"
}
websites = {
    'baidu': "https://www.baidu.com",
    '百度' : "https://www.baidu.com",
    'bilibili': "https://www.bilibili.com",
    'B站': "https://www.bilibili.com",
    'github': "https://github.com",
    'gitee': "https://gitee.com",
    'school_account': "https://pt.hnu.edu.cn/personal-center",
    '个人门户' : "https://pt.hnu.edu.cn/personal-center",
    'deepseek' : "https://chat.deepseek.com",
    'lmarena' : "https://arena.ai/zh",
    'robo_academy' : "https://robotics.hnu.edu.cn/",
    '学院官网' : "https://robotics.hnu.edu.cn/"
}

class GUIApp(ctk.CTk):
    def __init__(self, cmd_queue, result_queue_):
        super().__init__()
        self.current_label = None
        self.text_container = None
        self.main_frame = None
        self.bg_label = None
        self.bg_image = None
        self.input_entry = None
        self.secondary_label = None  # 用于下方文字
        self.opacity_slider = None  # 用于透明度滑块

        self.window_opacity = 0.95
        self.background_image_path = r"background.jpg"
        self.base_height = 70  # 高度固定
        self.min_width = 300  # 窗口最小宽度
        self.padding_x = 30  # 左侧文字边距
        self.animation_duration = 400
        self.font_family = "Microsoft YaHei UI"
        self.font_size = 18
        self.cmd_queue = cmd_queue
        self.result_queue = result_queue_

        # --- 字体测量工具 ---
        self.measure_font = tkfont.Font(family=self.font_family, size=self.font_size, weight="bold")

        # --- 窗口初始化 ---
        self.title("雨枫枫枫")
        self.screen_width = self.winfo_screenwidth()
        self.screen_height = self.winfo_screenheight()

        # 初始尺寸
        self.current_width = self.min_width
        self.update_geometry(self.current_width, self.base_height)

        self.resizable(False, False)
        self.attributes("-alpha", self.window_opacity)
        ctk.set_appearance_mode("System")

        self.withdraw()
        self.is_expanded = False
        self.waiting_for_input = False
        self.is_regulating_opacity = False  # 状态标记

        self.setup_ui()
        self.after(100, self.check_cmd_queue)

    def update_geometry(self, width, height):
        """核心工具：更新窗口大小并保持屏幕居中"""
        x = int(self.screen_width - (width / 2))
        y = int(self.screen_height - (height / 2))
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.current_width = width

    def calculate_required_width(self, text):
        """计算显示文本所需的窗口宽度"""
        text_width = self.measure_font.measure(text)
        total_width = text_width + self.padding_x * 2 + 40
        return max(total_width, self.min_width)

    def setup_ui(self):
        # 背景
        if os.path.exists(self.background_image_path):
            img = Image.open(self.background_image_path)
            self.bg_image = ctk.CTkImage(img, img, size=(2000, 500))
            self.bg_label = ctk.CTkLabel(self, text="", image=self.bg_image)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            self.bg_label.lower()
            print("找到背景图像文件")
        else:
            print("未找到背景图像文件")

        # 主容器
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=0, pady=0)

        # 文字容器
        self.text_container = ctk.CTkFrame(self.main_frame, height=self.base_height, fg_color="transparent")
        self.text_container.pack(fill="x", side="top")
        self.text_container.pack_propagate(False)

        # 初始 Label
        initial_text = "系统初始化..."
        self.current_label = ctk.CTkLabel(
            self.text_container, text=initial_text,
            font=(self.font_family, self.font_size, "bold"), anchor="w"
        )
        self.current_label.place(x=self.padding_x, rely=0.5, anchor="w")

        width = self.calculate_required_width(initial_text)
        self.update_geometry(width, self.base_height)

        # 输入框
        self.input_entry = ctk.CTkEntry(self.main_frame, font=(self.font_family, 14), height=35)
        self.input_entry.bind("<Return>", self.on_submit)

        # 预先创建滑块 (但不显示)
        self.opacity_slider = ctk.CTkSlider(
            self.main_frame,
            from_=0.1,
            to=1.0,
            number_of_steps=20,
            command=self.on_opacity_change,
            height=20
        )

    def check_cmd_queue(self):
        try:
            while True:
                msg_type, content = self.cmd_queue.get_nowait()
                if msg_type == "SHOW":
                    self.perform_show()
                elif msg_type == "HIDE":
                    self.perform_hide()
                elif msg_type == "UPDATE_TEXT":
                    self.perform_show()
                    self.animate_text_switch(content)
                elif msg_type == "ASK_INPUT":
                    self.perform_show()
                    self.waiting_for_input = True
                    self.after(50, self.expand_window)
                    self.animate_text_switch(content)
                elif msg_type == "UPDATE_TEXT_BELOW":
                    self.perform_show()
                    self.perform_update_text_below(content)
                elif msg_type == "RESET_WINDOW":
                    self.perform_reset_window()
                elif msg_type == "REGULATE_VISIBILITY":
                    self.perform_show()
                    self.animate_text_switch(content)
                    self.perform_regulate_visibility()
                elif msg_type == "EXIT":
                    self.perform_exit()
                    return  # 退出循环，不再检查队列
        except queue.Empty:
            pass
        self.after(100, self.check_cmd_queue)

    def perform_show(self):
        self.deiconify()
        self.attributes("-topmost", True)
        self.after(100, lambda: self.attributes("-topmost", False))

    def perform_hide(self):
        self.withdraw()

    def perform_update_text_below(self, text):
        target_height = self.base_height * 2
        self.update_geometry(self.current_width, target_height)
        y_pos = self.base_height + (self.base_height / 2)

        if self.secondary_label is None:
            self.secondary_label = ctk.CTkLabel(
                self.main_frame, text=text,
                font=(self.font_family, self.font_size, "bold"), anchor="w"
            )
            self.secondary_label.place(x=self.padding_x, y=y_pos, anchor="w")
        else:
            self.secondary_label.configure(text=text)
            self.secondary_label.place(x=self.padding_x, y=y_pos, anchor="w")

    def perform_regulate_visibility(self):
        # 1. 确保没有正在进行的输入或其他状态
        self.perform_reset_window()

        # 3. 展开窗口高度
        target_height = self.base_height * 2
        self.update_geometry(self.current_width, target_height)

        # 4. 显示滑块
        # 将滑块当前值设为当前窗口透明度
        current_alpha = self.attributes("-alpha")
        self.opacity_slider.set(current_alpha)

        # 放置在下半部分
        self.opacity_slider.place(relx=0.5, rely=0.75, anchor="center", relwidth=0.8)

        # 5. 设置状态并绑定回车键
        self.is_regulating_opacity = True
        # 绑定到主窗口，这样只要窗口有焦点，回车就生效
        self.bind("<Return>", self.on_finish_regulation)
        # 强制聚焦到窗口，确保能接收键盘事件
        self.focus_force()

    def on_opacity_change(self, value):
        """滑块回调：实时修改窗口透明度"""
        self.attributes("-alpha", value)
        self.window_opacity = value  # 更新记录的透明度

    def on_finish_regulation(self, event=None):
        """回车回调：结束调节，恢复窗口"""
        if self.is_regulating_opacity:
            # 1. 隐藏滑块
            self.opacity_slider.place_forget()

            # 2. 解除绑定
            self.unbind("<Return>")
            self.is_regulating_opacity = False

            # 3. 恢复窗口大小
            self.update_geometry(self.current_width, self.base_height)

            # 4. 通知 Controller 操作完成
            self.result_queue.put("DONE")

    def perform_reset_window(self):
        # 清理下方文字
        if self.secondary_label is not None:
            self.secondary_label.destroy()
            self.secondary_label = None

        # 清理输入框
        if self.is_expanded:
            self.input_entry.pack_forget()
            self.is_expanded = False
            self.waiting_for_input = False

        # 清理滑块 (如果正在调节中被外部强制重置)
        if self.is_regulating_opacity:
            self.opacity_slider.place_forget()
            self.unbind("<Return>")
            self.is_regulating_opacity = False

        self.update_geometry(self.current_width, self.base_height)

    def expand_window(self):
        if not self.is_expanded:
            self.is_expanded = True
            h = self.base_height * 2
            self.update_geometry(self.current_width, h)
            self.input_entry.pack(fill="x", side="top", padx=self.padding_x, pady=(0, 0))
            self.input_entry.focus_force()

    def on_submit(self, event=None):
        # 输入框的回车处理
        user_text = self.input_entry.get()
        if user_text.strip():
            if self.waiting_for_input:
                self.result_queue.put(user_text)
                self.waiting_for_input = False

            self.input_entry.delete(0, "end")
            self.input_entry.pack_forget()
            self.is_expanded = False
            self.update_geometry(self.current_width, self.base_height)

    def animate_text_switch(self, new_text):
        if self.secondary_label is not None:
            self.perform_reset_window()

        target_width = self.calculate_required_width(new_text)
        current_height = self.base_height * 2 if self.is_expanded else self.base_height
        self.update_geometry(target_width, current_height)

        next_lbl = ctk.CTkLabel(
            self.text_container, text=new_text,
            font=(self.font_family, self.font_size, "bold"), anchor="w"
        )
        next_lbl.place(x=self.padding_x, rely=1.5, anchor="w")

        old_lbl = self.current_label
        steps = 30
        dt = self.animation_duration // steps

        def _anim(step):
            if step > steps:
                old_lbl.destroy()
                self.current_label = next_lbl
                return
            prog = 1 - pow(1 - (step / steps), 3)
            old_lbl.place(x=self.padding_x, rely=0.5 - prog, anchor="w")
            next_lbl.place(x=self.padding_x, rely=1.5 - prog, anchor="w")
            self.after(dt, _anim, step + 1)

        _anim(0)

    def perform_exit(self):
        print("正在退出 GUI...")
        self.quit()    # 停止 mainloop
        self.destroy() # 销毁窗口
        # sys.exit(0)  # 可选：如果需要强行结束整个 Python 进程

class GuiController:
    def __init__(self, cmd_queue, result_queue_):
        self.cmd_queue = cmd_queue
        self.result_queue = result_queue_

    def show(self):
        """[非阻塞] 显示窗口"""
        print("[Controller] 显示窗口")
        self.cmd_queue.put(("SHOW", None))

    def hide(self):
        """[非阻塞] 隐藏窗口"""
        print("[Controller] 隐藏窗口")
        self.cmd_queue.put(("HIDE", None))

    def update_text(self, text):
        """[非阻塞] 更新文字 (会自动显示窗口)"""
        print(f"[Controller] 更新文字: {text}")
        self.cmd_queue.put(("UPDATE_TEXT", text))

    def input_box(self, prompt_text="请输入内容"):
        """[阻塞] 弹出输入框，等待用户输入回车"""
        while not self.result_queue.empty():
            self.result_queue.get()
        print(f"[Controller] 等待用户输入...")
        self.cmd_queue.put(("ASK_INPUT", prompt_text))
        result = self.result_queue.get()
        print(f"[Controller] 收到输入: {result}")
        return result

    def update_text_below(self, text):
        """[非阻塞] 保持窗口宽度不变，高度翻倍，在原文字下方显示新文字"""
        print(f"[Controller] 更新下方文字: {text}")
        self.cmd_queue.put(("UPDATE_TEXT_BELOW", text))

    def reset_window(self):
        """[非阻塞] 移除下方文字/滑块，恢复窗口到初始高度"""
        print("[Controller] 重置窗口")
        self.cmd_queue.put(("RESET_WINDOW", None))

    def regulate_visibility(self, prompt_text="调节透明度"):
        """
        [阻塞] 窗口高度翻倍，显示滑块调节透明度。
        用户调节滑块后按下 Enter 键，函数返回，窗口恢复。
        """
        # 清空队列防止旧数据干扰
        while not self.result_queue.empty():
            self.result_queue.get()

        print(f"[Controller] 开启透明度调节: {prompt_text}")
        self.cmd_queue.put(("REGULATE_VISIBILITY", prompt_text))

        # 阻塞等待用户按下回车
        self.result_queue.get()
        print("[Controller] 透明度调节完成")

    def exit_gui(self):
        """[非阻塞] 退出程序，关闭窗口"""
        print("[Controller] 发送退出指令")
        self.cmd_queue.put(("EXIT", None))

class KeyWord:
    def __init__(self):
        print("唤醒词初始化开始")
        self.porcupine = pvporcupine.create(access_key=ACCESS_KEY,
                                            keywords=['你好雨枫'],
                                            keyword_paths=[KEYWORD_PATH],
                                            model_path=PORCUPINE_MODEL_PATH) # 初始化 Porcupine
        self.pa = pyaudio.PyAudio()
        self.audio_stream = self.pa.open(rate=self.porcupine.sample_rate,
                                         channels=1,
                                         format=pyaudio.paInt16,
                                         input=True,
                                         frames_per_buffer=self.porcupine.frame_length) # 初始化 PyAudio 录音
        print("唤醒词初始化完成")

    def keyword_wakeup(self, gui_controller):
        print("等待唤醒...")
        if WAKE_UP_MODE == "keyboard":
            key_word = gui_controller.input_box("输入1唤醒")
            if key_word:
                return True
        elif WAKE_UP_MODE == "audio":
            try:
                while True:
                    # 读取麦克风音频流
                    pcm = self.audio_stream.read(self.porcupine.frame_length)
                    # 将音频流解包为数字格式
                    pcm = struct.unpack_from("h" * self.porcupine.frame_length, pcm)
                    # 让 Porcupine 处理音频
                    keyword_index = self.porcupine.process(pcm)
                    # 如果检测到唤醒词 (index >= 0)
                    if keyword_index >= 0:
                        print("检测到唤醒词！启动助手...")
                        return True  # 返回 True 表示被唤醒了
            except KeyboardInterrupt:
                if self.porcupine:
                    self.porcupine.delete()
                if self.audio_stream:
                    self.audio_stream.close()
                if self.pa:
                    self.pa.terminate()
        return None

class CamRecognize:
    def __init__(self):
        print("目标识别初始化开始")
        self.camera_index=0
        self.model = YOLO(YOLO_MODEL_PATH)
        self.en_to_zh = {
            'person': '人',
            'bicycle': '自行车',
            'car': '汽车',
            'motorcycle': '摩托车',
            'airplane': '飞机',
            'bus': '公交车',
            'train': '火车',
            'truck': '卡车',
            'boat': '船',
            'traffic light': '交通信号灯',
            'fire hydrant': '消防栓',
            'stop sign': '停车标志',
            'parking meter': '停车计时器',
            'bench': '长椅',
            'bird': '鸟',
            'cat': '猫',
            'dog': '狗',
            'horse': '马',
            'sheep': '羊',
            'cow': '牛',
            'elephant': '大象',
            'bear': '熊',
            'zebra': '斑马',
            'giraffe': '长颈鹿',
            'backpack': '背包',
            'umbrella': '雨伞',
            'handbag': '手提包',
            'tie': '领带',
            'suitcase': '行李箱',
            'frisbee': '飞盘',
            'skis': '滑雪板',
            'snowboard': '单板滑雪板',
            'sports ball': '运动球',
            'kite': '风筝',
            'baseball bat': '棒球棒',
            'baseball glove': '棒球手套',
            'skateboard': '滑板',
            'surfboard': '冲浪板',
            'tennis racket': '网球拍',
            'bottle': '瓶子',
            'wine glass': '红酒杯',
            'cup': '杯子',
            'fork': '叉子',
            'knife': '刀',
            'spoon': '勺子',
            'bowl': '碗',
            'banana': '香蕉',
            'apple': '苹果',
            'sandwich': '三明治',
            'orange': '橙子',
            'broccoli': '西兰花',
            'carrot': '胡萝卜',
            'hot dog': '热狗',
            'pizza': '披萨',
            'donut': '甜甜圈',
            'cake': '蛋糕',
            'chair': '椅子',
            'couch': '沙发',
            'potted plant': '盆栽植物',
            'bed': '床',
            'dining table': '餐桌',
            'toilet': '厕所',
            'tv': '电视',
            'laptop': '笔记本电脑',
            'mouse': '鼠标',
            'remote': '遥控器',
            'keyboard': '键盘',
            'cell phone': '手机',
            'microwave': '微波炉',
            'oven': '烤箱',
            'toaster': '烤面包机',
            'sink': '水槽',
            'refrigerator': '冰箱',
            'book': '书',
            'clock': '时钟',
            'vase': '花瓶',
            'scissors': '剪刀',
            'teddy bear': '泰迪熊',
            'hair drier': '吹风机',
            'toothbrush': '牙刷',
            'furry' : 'furry'
        }
        print("目标识别初始化完成")

    def return_yolo_result(self):
        recognition_result = self.capture_and_analyze()
        if not recognition_result:
            return "未检测到任何目标。"
        else:
            results = []
            for yolo_name, yolo_count in recognition_result.items():
                one_result = [self.en_to_zh.get(yolo_name, yolo_name), yolo_count]
                results.append(one_result)
            return results

    def capture_and_analyze(self):
        # 1. 打开摄像头
        yolo_cap = cv2.VideoCapture(self.camera_index)
        if not yolo_cap.isOpened():
            print("错误：无法打开摄像头")
            return {}
        # 2. 摄像头预热 (重要步骤)
        # 摄像头刚打开时通常需要几帧来自动调整曝光和白平衡，否则照片可能是黑的
        for _ in range(15):
            yolo_cap.read()
        # 3. 拍摄正式照片
        yolo_ret, yolo_frame = yolo_cap.read()
        # 4. 立即释放摄像头资源
        yolo_cap.release()
        if not yolo_ret:
            print("错误：无法获取画面")
            return {}
        # 只需要对单张图片进行推理，不需要 stream=True
        yolo_results = self.model(yolo_frame)
        # 6. 解析结果
        yolo_result = yolo_results[0]  # 获取第一张图（也是唯一一张）的结果
        detected_objects = []
        # 遍历检测框
        if yolo_result.boxes:
            for box in yolo_result.boxes:
                cls_id = int(box.cls[0])  # 获取类别ID
                class_name = yolo_result.names[cls_id]  # 获取类别名称
                detected_objects.append(class_name)
        # 7. 统计数量
        # 使用 Counter 快速统计，例如 ['person', 'person', 'car'] -> {'person': 2, 'car': 1}
        counts = dict(Counter(detected_objects))
        return counts

class SerialControl:
    def __init__(self):
        print("串口初始化开始")
        self.baudrate = 9600
        if USE_SERIAL:
            ports = serial.tools.list_ports.comports()
            for i, port in enumerate(ports):
                if 'CH340' in port.description:
                    self.ser = serial.Serial(port.device, self.baudrate, timeout=0.1)
            if self.ser.is_open:
                print("串口打开成功")
            self.LED_state = "OFF"
            self.FAN_state = "OFF"
        print("串口初始化完成")

    def send_and_check_cmd(self, content):
        self.ser.write(('@' + content + '\r\n').encode('utf-8'))

        time.sleep(0.3)

        while self.ser.in_waiting > 0:
            line = self.ser.readline()
            if line:
                recv_text = line.decode('utf-8').rstrip('\r\n')
                print(recv_text)
                if ('LED_ON_FINISH' in recv_text or 'LED_OFF_FINISH' in recv_text
                        or 'FAN_ON_FINISH' in recv_text or 'FAN_OFF_FINISH' in recv_text or 'LED_SHINE_ON' in recv_text):
                    return "success"
                else:
                    return "fail"
            return "fail"
        return None

    def get_LED_state(self):
        return self.LED_state

    def set_LED_state(self, state):
        self.LED_state = state

    def get_FAN_state(self):
        return self.FAN_state

    def set_FAN_state(self, state):
        self.FAN_state = state

    def clear_port(self):
        self.ser.close()
        print("串口已关闭")

class TakeCommand:
    def __init__(self):
        print("语音识别初始化完开始")
        self.r = sr.Recognizer()
        self.sound_recognize_device = "cuda" if torch.cuda.is_available() else "cpu"
        self.asr_model = AutoModel(model=SOUND_RECOGNIZE_MODEL,
                                   disable_update=True,
                                   trust_remote_code=False,
                                   device=self.sound_recognize_device)

        with open(BOW_MODEL_PATH+"vectorizer.pkl", "rb") as f:
            self.vectorizer = pickle.load(f)
        with open(BOW_MODEL_PATH+"X.pkl", "rb") as f:
            self.X = pickle.load(f)
        with open(BOW_MODEL_PATH+"labels.pkl", "rb") as f:
            self.labels = pickle.load(f)

        self.threshold = 0.3
        print("语音识别初始化完成")

    def take_command_google(self):
        with sr.Microphone() as source:
            print("正在监听...")
            self.r.pause_threshold = 1 # 说话停顿1秒后认为结束
            audio = self.r.listen(source)

        try:
            print("正在识别...")
            # 默认使用Google识别，无需key但需科学上网。
            # 如果国内网络环境不佳，后文会介绍离线方案。
            sound_recognize_query = self.r.sound_recognize_google(audio, language='zh-CN')
            print(f"识别结果: {sound_recognize_query}\n")
        except Exception as e:
            print("没听清，请再说一遍...")
            print(e)
            return "None"
        return sound_recognize_query

    def take_command_qwen(self):
        # 录音参数设置
        with sr.Microphone() as source:
            print("正在监听...")
            # 动态调整底噪
            self.r.adjust_for_ambient_noise(source, duration=0.5)
            self.r.pause_threshold = 0.8  # 说话停顿0.8秒认为结束

            try:
                # 录音
                audio = self.r.listen(source, timeout=5, phrase_time_limit=10)
            except sr.WaitTimeoutError:
                return ""

        # --- 2. 保存音频到本地 ---
        # FunASR 必须读取文件路径，不能直接读内存流
        temp_file = "temp_instruction.wav"
        with open(temp_file, "wb") as f:
            f.write(audio.get_wav_data())

        # --- 3. 调用模型识别 ---
        try:
            res = self.asr_model.generate(input=temp_file, language="zh", use_itn=True, batch_size_s=60)
            # 提取文字
            text_result = res[0]['text']

            text_result = text_result.strip()
            print(f"识别结果: {text_result}")

            return text_result

        except Exception as e:
            print(f"ASR Error: {e}")
            return ""
        finally:
            # 清理临时文件
            if os.path.exists(temp_file):
                os.remove(temp_file)

    @staticmethod
    def remove_angle_brackets_manual(text):  # 移除识别结果中的标签
        result = []
        i = 0
        length = len(text)
        while i < length:
            if text[i] == '<':
                # 跳过直到遇到下一个 '>'
                while i < length and text[i] != '>':
                    i += 1
                # 跳过 '>' 本身
                if i < length and text[i] == '>':
                    i += 1
            else:
                result.append(text[i])
                i += 1
        return ''.join(result)

    def extract_command(self, in_text):
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s]', '', in_text)
        text = text.lower()
        stopwords = {"的", "了", "是", "我", "想", "要", "一下", "吧", "啊", "吗", "呢", "帮"}
        words = jieba.lcut(text)
        words = [w.strip() for w in words if w.strip() and w not in stopwords]
        pre_processed = " ".join(words)
        if not pre_processed:
            return "unknown"
        vec = self.vectorizer.transform([pre_processed])
        sims = cosine_similarity(vec, self.X).flatten()
        idx = sims.argmax()
        if sims[idx] >= self.threshold:
            return self.labels[idx]
        return "unknown"

    def get_commands(self, gui_controller):
        global TAKE_COMMAND_MODE

        if TAKE_COMMAND_MODE == "keyboard":
            in_command = gui_controller.input_box("输入指令").lower()
        elif TAKE_COMMAND_MODE == "qwen":
            in_command = self.take_command_qwen().lower()
        elif TAKE_COMMAND_MODE == "google":
            in_command = self.take_command_google().lower()
        else:
            in_command = None
        raw_command = self.remove_angle_brackets_manual(in_command)
        exe_command = self.extract_command(raw_command)
        return raw_command, exe_command

class SoundPlay:
    def __init__(self):
        print("播放器初始化开始")
        pygame.mixer.init()
        pygame.init()
        self.sounds = {
            'temp_sound' : r"sound/bug.wav",
            'bye_sound' : r"sound/bye.wav",
            'feishu_sound' : r"sound/feishu.wav",
            'manbo_sound' : r"sound/manbo.wav",
            'QQ_sound' : r"sound/QQ.wav",
            'see_sound' : r"sound/seesee.wav",
            'vscode_sound' : r"sound/vscode.wav",
            'wechat_sound' : r"sound/wechat.wav",
            'music_sound' : r"sound/music.wav"
        }
        print("正在打开语音合成服务器")
        try:
            self.server_process = subprocess.Popen([TTS_PY_EXE_PATH, SCRIPT_FILE_PATH], cwd=CWD_PATH)
            time.sleep(40)
            print("服务器启动成功")
        except Exception as e:
            print(f"服务器启动失败：{e}")
        print("正在切换模型...")
        self.params = {
            "gpt_model_path": TTS_GPT_MODEL_PATH,
            "sovits_model_path": TTS_SOVITS_MODEL_PATH
        }
        try:
            response = requests.get(f"{TTS_API_URL}/set_model", params=self.params)

            if response.status_code == 200:
                print("模型切换成功！")
            else:
                print(f"模型切换失败: {response.status_code}")
                print(response.text)
        except Exception as e:
            print(f"连接错误: {e}")
        print("播放器初始化完成")

    def sound_play_and_reset(self, audio_file_path):
        pygame.mixer.music.load(audio_file_path)
        pygame.mixer.music.play()

        # 设置音乐结束事件
        music_end = pygame.USEREVENT + 1
        pygame.mixer.music.set_endevent(music_end)

        # 等待音乐结束（事件循环示例，实际可能嵌入主循环）
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == music_end:
                    waiting = False
                    break
            # 可做其他事情，或简单延时
            time.sleep(0.1)
        pygame.mixer.music.load(self.sounds.get("temp_sound"))

    def play_audio(self, kind):
        try:
            audio_file_path = self.sounds.get(kind, kind)
            self.sound_play_and_reset(audio_file_path)

        except pygame.error as e:
            print(f"无法播放文件: {e}")

    def speak(self, text_to_say):
        print(f"正在请求: {text_to_say} ...")
        #【关键修改】改为 GET 请求，参数放在 params 里
        params = {
            "text": text_to_say,
            "text_language": "zh",
            "refer_wav_path": TTS_REF_AUDIO_PATH,
            "prompt_text": TTS_REF_TEXT,
            "prompt_language": TTS_REF_LANG,
        }
        try:
            # 发送 GET 请求
            response = requests.get(TTS_API_URL, params=params)
            # 检查状态码
            if response.status_code == 200:
                # 检查返回的是不是音频数据
                content_type = response.headers.get("Content-Type", "")
                if "json" in content_type:
                    print("失败：API 返回了 JSON 错误信息：")
                    print(response.json())
                    return
                # 保存文件
                filename = "result.wav"
                with open(filename, "wb") as f:
                    f.write(response.content)
                print(f"合成成功！文件已保存为 {filename}")
                self.sound_play_and_reset(r"result.wav")
            else:
                print(f"请求失败，状态码: {response.status_code}")
        except Exception as e:
            print(f"错误: {e}")

    def exit_server(self): # 关闭服务器
        if self.server_process:
            if self.server_process.poll() is None: # 检查进程是否还在运行
                print("正在关闭语音合成服务器进程...")
                self.server_process.terminate()  # 尝试温和关闭

def find_and_open_target_folder(folder_name, gui_controller):
    folder_results = []
    print(f"准备开始搜索文件夹: [{folder_name}]")
    # 1. 获取电脑上所有的磁盘盘符 (C:\, D:\, E:\ ...)
    # 这样可以确保即使你在D盘运行代码，也能找到E盘的文件夹
    drives = [f"{d}:\\" for d in string.ascii_uppercase if os.path.exists(f"{d}:\\")]

    # 2. 遍历每一个磁盘
    for drive in drives:
        print(f"正在扫描驱动器: {drive} ...")
        gui_controller.update_text(f"正在扫描驱动器: {drive} ...")

        # os.walk 会递归遍历所有子目录
        # root: 当前路径, dirs: 当前路径下的文件夹列表, files: 文件列表
        for root, dirs, files in os.walk(drive):

            # --- 优化：跳过系统目录和垃圾箱，加快搜索速度 ---
            # 如果不想跳过，可以注释掉下面这几行
            ignore_list = ['$RECYCLE.BIN', 'System Volume Information', 'Windows', 'Program Files', '.git', 'Temp']
            # 修改 dirs 列表会直接影响 os.walk 下一次遍历的深度（剪枝）
            dirs[:] = [d for d in dirs if d not in ignore_list]

            # 3. 检查当前目录下是否有我们要找的文件夹
            if folder_name in dirs:
                full_path = os.path.join(root, folder_name)

                print(f"找到目标！")
                print(f"路径: {full_path}")
                folder_results.append(full_path)
    return folder_results

def target_abstract(text):
    # 移除标点符号
    en_punctuation = string.punctuation # 英文标点
    cn_punctuation = (
        "，。！？；：“”‘’（）【】《》—…、·"
        "！？｡。＂＃＄％＆＇（）＊＋，－／：；＜＝＞＠［＼］＾＿｀｛｜｝～｟｠｢｣､、〃》「」『』【】〔〕〖〗〘〙〚〛〜〝〞〟〰〾〿–—‘'‛“”„‟…‧﹏."
    ) # 中文标点符号
    all_punctuation = en_punctuation + cn_punctuation # 所有要删除的标点符号
    for p in all_punctuation:
        text = text.replace(p, "")

    # 移除语气词和干扰项
    words_to_remove = [
        "啊", "呀", "哇", "哪", "呢", "吧", "吗", "嘛", "呗", "啦",
        "喽", "哟", "哦", "噢", "喔", "呃", "嗯", "哼", "唉", "嗨",
        "喂", "嘿", "哈", "嘻", "呵", "哎", "哟", "耶", "呸", "咦",
        "呐", "咯", "咧", "哩", "呜", "呼", "呵", "把", "打开", "登录"
    ]
    for word in words_to_remove:
        text = text.replace(word, "")
    return text

def external_logic_loop(controller_):
    global WAKE_UP_MODE
    global TAKE_COMMAND_MODE

    visible_control = True # 窗口是否可见
    if WAKE_UP_MODE == "audio":
        continue_chat = False  # 连续对话
    else:
        continue_chat = True  # 连续对话
    condition_control = 0  # 状态机：0 : 待唤醒 1 : 准备接受指令
    keyword = KeyWord()
    cam_recognize = CamRecognize()
    take_command = TakeCommand()
    sound_play = SoundPlay()
    serial_control = SerialControl()
    while True:
        if condition_control == 0:
            if visible_control and WAKE_UP_MODE == "audio":
                controller_.update_text("等待唤醒...")
            if keyword.keyword_wakeup(controller_):
                controller_.update_text("曼波~")
                sound_play.play_audio("manbo_sound")
                condition_control = 1
                visible_control = True
        elif condition_control == 1:
            controller_.update_text_below("你说，我听着呢")
            raw_text, query = take_command.get_commands(controller_)
            print(query)
            controller_.update_text_below(raw_text)
            time.sleep(0.5)
            # 逻辑判断
            if query == "check_time":
                str_time = datetime.datetime.now().strftime("%H:%M:%S")
                controller_.update_text(f"现在的时间是 {str_time}")
                sound_play.speak(f"现在的时间是 {str_time}")

            elif query == "open_light":
                if not USE_SERIAL:
                    controller_.update_text("串口被禁用了你个笨蛋")
                    sound_play.speak("串口被禁用了你个笨蛋")
                else:
                    if serial_control.get_LED_state() == "ON":
                        controller_.update_text("灯已经开了你盐津虾吗")
                        sound_play.speak("灯已经开了你盐津虾吗")
                    else:
                        task = serial_control.send_and_check_cmd("LED_ON")
                        if task == "success":
                            controller_.update_text("开了")
                            sound_play.speak("开了")
                            serial_control.set_LED_state("ON")
                        elif task == "fail":
                            controller_.update_text("坏了，失败了")
                            sound_play.speak("坏了，失败了")

            elif query == "open_flashlight":
                if not USE_SERIAL:
                    controller_.update_text("串口被禁用了你个笨蛋")
                    sound_play.speak("串口被禁用了你个笨蛋")
                else:
                    if serial_control.get_LED_state() == "SHINE":
                        controller_.update_text("灯已经在闪了你盐津虾吗")
                        sound_play.speak("灯已经在闪了你盐津虾吗")
                    else:
                        task = serial_control.send_and_check_cmd("LED_SHINE_ON")
                        if task == "success":
                            controller_.update_text("看我闪瞎你的眼睛")
                            sound_play.speak("看我闪瞎你的眼睛")
                            serial_control.set_LED_state("SHINE")
                        elif task == "fail":
                            controller_.update_text("坏了，失败了")
                            sound_play.speak("坏了，失败了")

            elif query == "off_light":
                if not USE_SERIAL:
                    controller_.update_text("串口被禁用了你个笨蛋")
                    sound_play.speak("串口被禁用了你个笨蛋")
                else:
                    if serial_control.get_LED_state() == "OFF":
                        controller_.update_text("灯已经关了你盐津虾吗")
                        sound_play.speak("灯已经关了你盐津虾吗")
                    else:
                        task = serial_control.send_and_check_cmd("LED_OFF")
                        if task == "success":
                            controller_.update_text("关了")
                            sound_play.speak("关了")
                            serial_control.set_LED_state("OFF")
                        elif task == "fail":
                            controller_.update_text("坏了，失败了")
                            sound_play.speak("坏了，失败了")

            elif query == "open_fan":
                if not USE_SERIAL:
                    controller_.update_text("串口被禁用了你个笨蛋")
                    sound_play.speak("串口被禁用了你个笨蛋")
                else:
                    if serial_control.get_FAN_state() == "ON":
                        controller_.update_text("风扇已经开了你盐津虾吗")
                        sound_play.speak("风扇已经开了你盐津虾吗")
                    else:
                        task = serial_control.send_and_check_cmd("FAN_ON")
                        if task == "success":
                            controller_.update_text("开了")
                            sound_play.speak("开了")
                            serial_control.set_FAN_state("ON")
                        elif task == "fail":
                            controller_.update_text("坏了，失败了")
                            sound_play.speak("坏了，失败了")

            elif query == "off_fan":
                if not USE_SERIAL:
                    controller_.update_text("串口被禁用了你个笨蛋")
                    sound_play.speak("串口被禁用了你个笨蛋")
                else:
                    if serial_control.get_FAN_state() == "OFF":
                        controller_.update_text("风扇已经关了你盐津虾吗")
                        sound_play.speak("风扇已经关了你盐津虾吗")
                    else:
                        task = serial_control.send_and_check_cmd("FAN_OFF")
                        if task == "success":
                            controller_.update_text("关了")
                            sound_play.speak("关了")
                            serial_control.set_FAN_state("OFF")
                        elif task == "fail":
                            controller_.update_text("坏了，失败了")
                            sound_play.speak("坏了，失败了")

            elif query == "open_or_launch":
                target = target_abstract(raw_text)
                # 首先在应用中查找
                open_path = apps.get(target, "NOTFOUND")
                if open_path == "NOTFOUND":
                    # 在网站中查找
                    open_path = websites.get(target, "NOTFOUND")
                    if open_path == "NOTFOUND":
                        # 如果直接输入网址
                        if '网站' in raw_text or '网址' in raw_text:
                            sound_play.speak("输入网址")
                            open_path = controller_.input_box("输入网址")
                            controller_.update_text("正在进入该网址")
                            sound_play.speak("正在进入该网址")
                            webbrowser.open(open_path)
                        else:
                            controller_.update_text(f"逗我呢，根本没有{target}这玩意")
                            sound_play.speak(f"逗我呢，根本没有{target}这玩意")
                    else:
                        controller_.update_text(f"正在打开{target}")
                        sound_play.speak(f"正在打开{target}")
                        open_path = websites.get(target, "https://www.baidu.com")
                        webbrowser.open(open_path)
                else:
                    controller_.update_text(f"正在打开{target}")
                    sound_play.speak(f"正在打开{target}")
                    os.startfile(open_path)

            elif query == "cam_recognize":
                controller_.update_text("别急，让我康康")
                sound_play.play_audio("see_sound")
                text_result = "检测到了"
                yolo_results = cam_recognize.return_yolo_result()
                for one_result in yolo_results:
                    item_name, item_count = one_result
                    text_result += f"{item_count}个{item_name},"
                controller_.update_text(text_result)
                sound_play.speak(text_result)

            elif query == "change_chat_mode":
                if continue_chat:
                    continue_chat = False
                    controller_.update_text("切换为单次对话模式")
                    sound_play.speak("切换为单次对话模式")
                else:
                    continue_chat = True
                    controller_.update_text("切换为连续对话模式")
                    sound_play.speak("切换为连续对话模式")

            elif query == "get_chat_mode":
                if continue_chat:
                    controller_.update_text("现在是连续对话模式")
                    sound_play.speak("现在是连续对话模式")
                else:
                    controller_.update_text("现在是单次对话模式")
                    sound_play.speak("现在是单次对话模式")

            elif query == "find_folder":
                sound_play.speak("输入文件夹名称")
                target_folder = controller_.input_box("输入文件夹名称")
                controller_.update_text("坐稳了老登，我要开始扫你的盘了")
                sound_play.speak("坐稳了老登，我要开始扫你的盘了")
                folder_find_result = find_and_open_target_folder(target_folder, controller_)
                result_num = len(folder_find_result)
                if result_num == 0:
                    controller_.update_text("找不到，累了，不找了")
                    sound_play.speak("找不到，累了，不找了")
                elif result_num == 1:
                    try:
                        controller_.update_text(f"正在打开{target_folder}")
                        sound_play.speak(f"正在打开{target_folder}")
                        os.startfile(folder_find_result[0])
                        print("已在资源管理器中打开。")
                        condition_control = 0
                    except Exception as e:
                        print(f"打开出错: {e}")
                else:
                    controller_.update_text(f"一共找到了{result_num}个结果，要不要看看哪个是你想要的")
                    sound_play.speak(f"一共找到了{result_num}个结果，要不要看看哪个是你想要的")
                    while True:
                        confirm_1 = False
                        controller_.update_text_below("你说，我听着呢")
                        raw_text, query_1 = take_command.get_commands(controller_)
                        controller_.update_text_below(raw_text)
                        time.sleep(0.5)
                        if '不' in query_1 or 'no' in query_1 or 'NO' in query_1:
                            confirm_1 = False
                            break
                        elif '好' in query_1 or '行' in query_1 or '要' in query_1 or 'ok' in query_1 or 'OK' in query_1:
                            confirm_1 = True
                            break
                        elif not query_1:
                            controller_.update_text("你倒是说词啊")
                            sound_play.speak("你倒是说词啊")
                        else:
                            controller_.update_text("没听懂")
                            sound_play.speak("没听懂")

                    if confirm_1:
                        index_1 = 0
                        for result in folder_find_result:
                            index_1 += 1
                            controller_.update_text(result)
                            sound_play.speak(f"这是第{index_1}个，要打开它吗")
                            while True:
                                controller_.update_text_below("你说，我听着呢")
                                confirm_2 = False
                                raw_text, query_2 = take_command.get_commands(controller_)
                                controller_.update_text_below(raw_text)
                                time.sleep(0.5)
                                if '不' in query_2 or 'no' in query_2 or 'NO' in query_2:
                                    confirm_2 = False
                                    break
                                elif '好' in query_2 or '行' in query_2 or '要' in query_2 or 'ok' in query_2 or 'OK' in query_2:
                                    confirm_2 = True
                                    break
                                elif not query_2:
                                    controller_.update_text("你倒是说词啊")
                                    sound_play.speak("你倒是说词啊")
                                else:
                                    controller_.update_text("没听懂")
                                    sound_play.speak("没听懂")
                            if confirm_2:
                                # 4. 打开文件夹
                                try:
                                    controller_.update_text(f"正在打开{target_folder}")
                                    sound_play.speak(f"正在打开{target_folder}")
                                    os.startfile(result)
                                    print("已在资源管理器中打开。")
                                    condition_control = 0
                                except Exception as e:
                                    print(f"打开出错: {e}")
                                break
                            else:
                                continue

            elif query == "visibility_regulate":
                sound_play.speak("拖动滑块调节透明度，回车键退出")
                controller_.regulate_visibility("调节窗口透明度")

            elif query == "audio_input_mode":
                controller_.update_text("切换为语音输入")
                sound_play.speak("切换为语音输入")
                WAKE_UP_MODE = "audio"
                TAKE_COMMAND_MODE = "qwen"
                condition_control = 0

            elif query == "keyboard_input_mode":
                controller_.update_text("切换为键盘输入")
                sound_play.speak("切换为键盘输入")
                WAKE_UP_MODE = "keyboard"
                TAKE_COMMAND_MODE = "keyboard"
                condition_control = 0

            elif query == "hide_window":
                controller_.update_text("拜拜了您嘞~")
                sound_play.play_audio("bye_sound")
                condition_control = 0
                visible_control = False
                controller_.hide()

            elif query == "quit":
                controller_.update_text("下班了，下班了")
                sound_play.speak("下班了，下班了")
                sound_play.exit_server() # 先关闭服务器
                if USE_SERIAL:
                    serial_control.clear_port()
                controller_.exit_gui()

            else:
                controller_.update_text("没听懂，说的什么玩意")
                sound_play.speak("没听懂，说的什么玩意")
                condition_control = 0
                visible_control = False
                controller_.hide()

            if not continue_chat:
                condition_control = 0

if __name__ == "__main__":
    # 1. 创建消息队列
    msg_queue = queue.Queue()  # 外部 -> GUI
    result_queue = queue.Queue()  # GUI -> 外部

    # 2. 创建 GUI 实例，传入队列
    app = GUIApp(msg_queue, result_queue)

    # 3. 创建控制器实例
    controller = GuiController(msg_queue, result_queue)

    # 4. 创建并启动业务线程 (Daemon=True 表示主程序退出时它也会自动退出)
    worker_thread = threading.Thread(target=external_logic_loop, args=(controller,), daemon=True)
    worker_thread.start()

    # 5. 启动 GUI (这行必须在最后，因为它会阻塞)
    app.mainloop()