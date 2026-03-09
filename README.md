# 局域网文件与文本传输

PC 端运行桌面程序，启动服务后可在同一局域网内的手机/其他设备通过扫码或打开链接，进行**文件上传/下载**和**文本发送/查看**。

## 功能

- **PC 端**：启动/关闭服务，界面显示二维码与可点击的服务地址
- **手机/其他设备**：扫描二维码或打开链接，进入 Web 页面
  - 上传文件到 PC
  - 下载 PC 上已上传的文件
  - 发送文本到 PC，并查看已接收的文本

## 环境

- Python 3.8+
- 依赖见 `requirements.txt`

## 安装与运行

```bash
cd lan-transfer
pip install -r requirements.txt
python gui.py
```

或先只启动后端（无桌面界面）：

```bash
python server.py
```

浏览器访问终端里打印的地址（如 `http://192.168.x.x:5001`）即可。

## 使用步骤

1. 在 PC 上运行 `python gui.py`
2. 点击「启动服务」
3. 界面会显示二维码和 `http://<本机IP>:5001` 的链接
4. 手机连同一 WiFi，用系统相机或扫码 App 扫二维码，或浏览器打开该链接
5. 在网页中上传文件、下载文件、发送/查看文本

## 项目结构

```
lan-transfer/
├── requirements.txt
├── README.md
├── server.py       # Flask 后端（上传/下载/文本接口）
├── gui.py          # PC 桌面程序（启停服务 + 二维码）
├── templates/
│   └── index.html  # 手机端 Web 界面
└── uploads/        # 上传文件保存目录（自动创建）
```

## 端口与安全

- 默认端口：`5001`，可在 `server.py` 和 `gui.py` 中修改 `PORT` / `port`
- 仅限局域网使用，请勿暴露到公网
