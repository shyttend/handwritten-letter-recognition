import socket
import torch
import numpy as np
from PIL import Image
import io
import json
import struct
from torchvision import transforms
from new_model import LeNet5
import threading
import base64


class PredictionServer:
    def __init__(self, host='127.0.0.1', port=8888):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # 加载模型
        self.model_path = r'D:\桌面\cs (2) (2)\saved_models\lenet5_images_100次_新模型.pth'
        self.classes = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K',
                        'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']

        # 加载模型
        self.model = self.load_model()

        # 定义图像预处理
        self.to_tensor = transforms.Compose([
            transforms.Grayscale(),
            transforms.Resize((28, 28)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5], std=[0.5])
        ])

        print("模型加载成功！")

    def load_model(self):
        """加载预训练模型"""
        try:
            model_dict = torch.load(self.model_path, map_location='cpu')
            model = LeNet5()
            model.load_state_dict(model_dict)
            model.eval()  # 设置为评估模式
            return model
        except Exception as e:
            print(f"模型加载失败: {e}")
            raise

    def predict_image(self, image_data):
        """对图像数据进行预测"""
        try:
            # 将字节数据转换为PIL图像
            image = Image.open(io.BytesIO(image_data)).convert('RGB')

            # 预处理图像
            input_tensor = self.to_tensor(image)
            input_tensor = input_tensor.unsqueeze(0)  # 添加batch维度

            # 预测
            with torch.no_grad():
                output = self.model(input_tensor)
                probabilities = torch.nn.functional.softmax(output[0], dim=0)
                predicted_class_index = output.numpy().argmax()
                predicted_class = self.classes[predicted_class_index]
                confidence = float(probabilities[predicted_class_index].numpy())

            return {
                'success': True,
                'predicted_class': predicted_class,
                'confidence': confidence,
                'probabilities': probabilities.numpy().tolist()
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def handle_client(self, client_socket, address):
        """处理单个客户端连接"""
        print(f"客户端 {address} 已连接")

        try:
            while True:
                # 接收数据长度（4字节）
                data_length_bytes = client_socket.recv(4)
                if not data_length_bytes:
                    break

                data_length = struct.unpack('!I', data_length_bytes)[0]

                # 接收实际数据
                data = b''
                remaining = data_length
                while remaining > 0:
                    chunk = client_socket.recv(min(4096, remaining))
                    if not chunk:
                        break
                    data += chunk
                    remaining -= len(chunk)

                if not data:
                    break

                # 解析请求
                try:
                    request = json.loads(data.decode('utf-8'))
                    action = request.get('action', '')

                    if action == 'predict':
                        # 获取base64编码的图像数据
                        image_base64 = request.get('image_data', '')
                        if image_base64:
                            # 解码base64图像数据
                            image_bytes = base64.b64decode(image_base64)

                            # 进行预测
                            result = self.predict_image(image_bytes)

                            # 发送响应
                            response = json.dumps(result).encode('utf-8')
                            response_length = struct.pack('!I', len(response))
                            client_socket.send(response_length + response)

                    elif action == 'ping':
                        # 心跳检测
                        response = json.dumps({'success': True, 'message': 'pong'}).encode('utf-8')
                        response_length = struct.pack('!I', len(response))
                        client_socket.send(response_length + response)

                except json.JSONDecodeError as e:
                    error_response = json.dumps({'success': False, 'error': '无效的JSON格式'}).encode('utf-8')
                    response_length = struct.pack('!I', len(error_response))
                    client_socket.send(response_length + error_response)

        except Exception as e:
            print(f"处理客户端 {address} 时出错: {e}")
        finally:
            client_socket.close()
            print(f"客户端 {address} 断开连接")

    def start(self):
        """启动服务器"""
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        print(f"预测服务器启动在 {self.host}:{self.port}")
        print("等待客户端连接...")

        try:
            while True:
                client_socket, address = self.server_socket.accept()
                # 为每个客户端创建新线程
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()

        except KeyboardInterrupt:
            print("\n服务器关闭")
        finally:
            self.server_socket.close()


if __name__ == "__main__":
    server = PredictionServer()
    server.start()