# 手写英文字母识别系统

毕业设计作品：基于改进型 LeNet-5 的手写英文字母识别，采用 **C/S 架构**（Android 手写客户端 + Python/PyTorch 推理服务端）。

## 仓库结构

```
android/          # Android 手写输入与识别客户端（Kotlin/Java + Socket）
dataset/          # 训练/测试用字母图像数据集
python-desktop/   # PC 端模型训练、推理服务、Tkinter 启动器（配套服务端）
```

> `python-desktop` 来自配套 PC 端工程；Android 客户端通过 Socket（默认端口 `8888`）将手写图像发送到服务端识别。

## 技术栈

- **模型**：PyTorch · 改进型 LeNet-5 · EMNIST Letters
- **服务端**：Python · Socket · Base64 图像传输 · Tkinter 启动器
- **客户端**：Android · 自定义画板 · Socket 通信
- **测试集准确率**：约 **98.57%**

## 快速开始

### 1. 启动 PC 服务端

```bash
cd python-desktop/saved_models
# 建议使用已配置好的虚拟环境 / 安装 torch、Pillow 等依赖
python launcher.py
```

或分别启动：

```bash
python serve.py    # 推理服务
python client.py   # PC 端测试客户端（可选）
```

### 2. 运行 Android 客户端

1. 用 Android Studio 打开 `android/`
2. 同步 Gradle 并运行到模拟器/真机
3. 在 App 中填写 PC 的局域网 IP，点击保存连接
4. 在黑色区域手写字母 → 点击识别

### 3. 训练模型（可选）

```bash
cd python-desktop
python train.py
```

请按本机数据集路径修改 `train.py` 中的 `ImageFolder` 路径，或使用本仓库 `dataset/`。

## 说明

- 已排除 Android `build/`、`.gradle/` 等构建产物，减小仓库体积
- 首次克隆后需自行配置 Android SDK（勿提交 `local.properties`）

## License

仅供学习与求职展示使用。
