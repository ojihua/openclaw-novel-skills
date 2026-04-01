# 七猫小说APP自动化部署指南

## 方案概述

使用Android模拟器 + Appium 绕过网页版验证码和防自动化机制，实现完全自动化发布。

## 系统架构

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   本机Agent     │────▶│  Appium服务器   │────▶│ Android模拟器   │
│  app_publisher  │     │   (localhost)   │     │  + 七猫APP      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## 部署步骤

### 1. 安装Android模拟器

推荐使用 **MuMu模拟器**（网易出品，稳定性好）：

```bash
# 下载MuMu模拟器
# https://mumu.163.com/

# 或者使用命令行安装（Linux）
# 下载安装包后运行
```

### 2. 在模拟器中安装七猫APP

1. 启动MuMu模拟器
2. 打开应用商店
3. 搜索"七猫小说"
4. 安装并打开

### 3. 在模拟器中登录七猫

1. 打开七猫APP
2. 点击"我的"
3. 使用手机号 **15867209881** 登录
4. 进入"作家中心"
5. 确保作品《天机秘录》已创建（如未创建需先创建）

### 4. 安装Appium（已完成）

```bash
# 已安装
appium --version  # 应显示 3.2.2
```

### 5. 安装Python依赖（已完成）

```bash
# 已安装
pip list | grep appium  # 应显示 appium-python-client
```

### 6. 启动Appium服务器

```bash
# 在新终端中运行
appium

# 应显示：
# [Appium] Welcome to Appium v3.2.2
# [Appium] Appium REST http interface listener started on 0.0.0.0:4723
```

### 7. 查看设备名称

```bash
# 确保模拟器已启动
adb devices

# 应显示：
# List of devices attached
# emulator-5554   device
```

### 8. 运行发布脚本

```bash
cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent

# 查看设置指南
python app_publisher.py --setup

# 发布单章
python app_publisher.py -c 1

# 批量发布
python app_publisher.py -r 1-10

# 指定设备（如果设备名称不同）
python app_publisher.py -c 1 -d emulator-5554
```

## 文件清单

| 文件 | 说明 |
|------|------|
| `app_publisher.py` | APP自动化发布主脚本 |
| `APP_SETUP_GUIDE.md` | 本部署指南 |

## 常见问题

### Q1: 找不到设备
```bash
# 检查adb
adb devices

# 如果没有显示设备，手动连接
adb connect 127.0.0.1:7555  # MuMu模拟器默认端口
```

### Q2: Appium连接失败
```bash
# 检查Appium是否运行
curl http://localhost:4723/wd/hub/status

# 应返回JSON响应
```

### Q3: 找不到元素
- 确保七猫APP已在前台
- 确保已在作家中心页面
- 检查元素ID是否正确（不同版本可能有差异）

### Q4: 输入内容失败
- 模拟器可能需要开启"允许模拟点击"
- 检查输入法设置

## 优势

1. **绕过网页验证码** - APP没有滑动验证码
2. **绕过防自动化** - APP检测机制更宽松
3. **完全自动化** - 无需人工干预
4. **稳定可靠** - 不受网页改版影响

## 下一步

1. 部署Android模拟器
2. 安装七猫APP并登录
3. 启动Appium服务器
4. 运行 `python app_publisher.py -c 1`
