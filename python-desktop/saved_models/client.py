import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageDraw
import io
import socket
import json
import struct
import base64
import threading


class PaintClient:
    def __init__(self, host='127.0.0.1', port=8888):
        self.host = host
        self.port = port
        self.client_socket = None

        # 画板设置
        self.canvas_width = 400
        self.canvas_height = 400
        self.brush_size = 10
        self.brush_color = 'white'
        self.bg_color = 'black'

        # 创建GUI
        self.setup_gui()

        # 连接服务器
        self.connect_to_server()

    def setup_gui(self):
        """设置GUI界面"""
        self.root = tk.Tk()
        self.root.title('手写字母识别客户端')

        # 创建画板
        self.canvas = tk.Canvas(
            self.root,
            width=self.canvas_width,
            height=self.canvas_height,
            bg=self.bg_color
        )
        self.canvas.pack()

        # 创建按钮框架
        button_frame = tk.Frame(self.root)
        button_frame.pack()

        # 预测按钮
        self.predict_button = tk.Button(
            button_frame,
            text='预测',
            command=self.predict,
            bg='lightblue',
            padx=20
        )
        self.predict_button.pack(side=tk.LEFT, padx=5, pady=5)

        # 清除按钮
        self.clear_button = tk.Button(
            button_frame,
            text='清除',
            command=self.clear_canvas,
            bg='lightcoral',
            padx=20
        )
        self.clear_button.pack(side=tk.LEFT, padx=5, pady=5)

        # 状态标签
        self.status_label = tk.Label(
            self.root,
            text="状态: 准备就绪",
            fg='green'
        )
        self.status_label.pack(pady=5)

        # 创建PIL图像用于绘图
        self.image = Image.new("RGB", (self.canvas_width, self.canvas_height), self.bg_color)
        self.draw = ImageDraw.Draw(self.image)

        # 绑定鼠标事件
        self.canvas.bind('<B1-Motion>', self.paint)

        # 处理窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def connect_to_server(self):
        """连接到服务器"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.update_status("已连接到服务器", 'green')

            # 启动心跳检测线程
            heartbeat_thread = threading.Thread(target=self.heartbeat, daemon=True)
            heartbeat_thread.start()

        except Exception as e:
            self.update_status(f"连接服务器失败: {e}", 'red')
            self.predict_button.config(state='disabled')

    def heartbeat(self):
        """心跳检测，保持连接活跃"""
        while True:
            try:
                if self.client_socket:
                    self.send_request({'action': 'ping'})
                threading.Event().wait(30)  # 每30秒发送一次心跳
            except:
                break

    def send_request(self, data):
        """发送请求到服务器"""
        try:
            # 将请求数据编码为JSON
            json_data = json.dumps(data).encode('utf-8')

            # 发送数据长度
            data_length = struct.pack('!I', len(json_data))
            self.client_socket.send(data_length)

            # 发送实际数据
            self.client_socket.send(json_data)

            # 接收响应长度
            response_length_bytes = self.client_socket.recv(4)
            if not response_length_bytes:
                return None
            response_length = struct.unpack('!I', response_length_bytes)[0]

            # 接收响应数据
            response_data = b''
            remaining = response_length
            while remaining > 0:
                chunk = self.client_socket.recv(min(4096, remaining))
                if not chunk:
                    break
                response_data += chunk
                remaining -= len(chunk)

            return json.loads(response_data.decode('utf-8'))

        except Exception as e:
            self.update_status(f"通信错误: {e}", 'red')
            return None

    def paint(self, event):
        """绘制轨迹"""
        x1, y1 = (event.x - self.brush_size), (event.y - self.brush_size)
        x2, y2 = (event.x + self.brush_size), (event.y + self.brush_size)

        # 在tkinter画布上绘制
        self.canvas.create_oval(
            x1, y1, x2, y2,
            fill=self.brush_color,
            outline=self.brush_color
        )

        # 在PIL图像上绘制
        self.draw.line(
            [x1, y1, x2, y2],
            fill=self.brush_color,
            width=self.brush_size * 2
        )

    def clear_canvas(self):
        """清除画板"""
        self.canvas.delete('all')
        self.image = Image.new("RGB", (self.canvas_width, self.canvas_height), self.bg_color)
        self.draw = ImageDraw.Draw(self.image)

    def predict(self):
        """发送预测请求"""
        try:
            self.update_status("正在预测...", 'orange')
            self.predict_button.config(state='disabled')

            # 将PIL图像转换为字节流
            img_byte_arr = io.BytesIO()
            self.image.save(img_byte_arr, format='PNG')
            img_byte_arr = img_byte_arr.getvalue()

            # 转换为base64编码
            img_base64 = base64.b64encode(img_byte_arr).decode('utf-8')

            # 发送预测请求
            response = self.send_request({
                'action': 'predict',
                'image_data': img_base64
            })

            if response and response.get('success'):
                predicted_class = response.get('predicted_class')
                confidence = response.get('confidence', 0)

                # 显示预测结果
                messagebox.showinfo(
                    "预测结果",
                    f'预测字母: {predicted_class}\n'
                    f'置信度: {confidence:.2%}'
                )
                self.update_status(f"预测完成: {predicted_class}", 'green')
            else:
                error_msg = response.get('error', '未知错误') if response else '服务器无响应'
                messagebox.showerror("错误", f"预测失败: {error_msg}")
                self.update_status("预测失败", 'red')

        except Exception as e:
            messagebox.showerror("错误", f"发生错误: {e}")
            self.update_status("发生错误", 'red')
        finally:
            self.predict_button.config(state='normal')

    def update_status(self, message, color):
        """更新状态标签"""
        self.status_label.config(text=f"状态: {message}", fg=color)
        self.root.update()

    def on_closing(self):
        """关闭窗口时的处理"""
        if self.client_socket:
            self.client_socket.close()
        self.root.destroy()

    def run(self):
        """运行客户端"""
        self.root.mainloop()


if __name__ == "__main__":
    client = PaintClient()
    client.run()