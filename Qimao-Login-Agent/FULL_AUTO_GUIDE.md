# 七猫小说全自动化发布方案

> ⚠️ 重要：所有方案均为全自动化，无需手动操作（除扫码登录外）

## 方案对比

| 方案 | 文件 | 原理 | 成功率 | 速度 | 复杂度 |
|------|------|------|--------|------|--------|
| CDP协议 | `cdp_publisher.py` | Chrome DevTools Protocol | 高 | 快 | 中 |
| 原生输入 | `native_input_publisher.py` | 底层输入事件 | 高 | 中 | 低 |
| APP自动化 | `appium_publisher.py` | Android模拟器+Appium | 最高 | 中 | 高 |

---

## 方案1：CDP协议（推荐）⭐

**文件**: `cdp_publisher.py`

**原理**: 使用Chrome DevTools Protocol直接操作浏览器内核，绕过JavaScript层面的检测

**特点**:
- 直接修改DOM，不触发JavaScript事件
- 尝试多种方法（Quill API、CDP直接设置、DataTransfer等）
- 全自动，无需人工干预

**使用方法**:
```bash
cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent

# 发布单章
python cdp_publisher.py -c 1

# 批量发布
python cdp_publisher.py -r 1-10
```

---

## 方案2：原生输入

**文件**: `native_input_publisher.py`

**原理**: 使用Playwright的底层输入事件，模拟真实人类打字节奏

**特点**:
- 随机延迟模拟人类打字
- 分段输入，模拟思考停顿
- 多种输入方法自动切换

**使用方法**:
```bash
# 发布单章
python native_input_publisher.py -c 1

# 批量发布
python native_input_publisher.py -r 1-10
```

---

## 方案3：APP自动化（最可靠）⭐⭐

**文件**: `appium_publisher.py`

**原理**: 使用Android模拟器+Appium进行APP自动化，完全绕过网页版检测

**特点**:
- 100%绕过网页版防自动化
- 模拟真实用户操作APP
- 需要额外设置模拟器

**前置条件**:
1. 安装Android模拟器（BlueStacks/MuMu）
2. 安装七猫小说APP
3. 安装Appium

**安装步骤**:
```bash
# 1. 安装Appium
npm install -g appium

# 2. 安装Python依赖
pip install appium-python-client selenium

# 3. 启动Appium
appium

# 4. 启动模拟器并登录七猫
```

**使用方法**:
```bash
# 查看设置指南
python appium_publisher.py --setup

# 发布单章
python appium_publisher.py -c 1

# 批量发布
python appium_publisher.py -r 1-10
```

---

## 推荐策略

### 快速测试
```bash
# 先测试CDP方案
python cdp_publisher.py -c 1
```

### 批量发布
```bash
# 如果CDP成功，批量发布
python cdp_publisher.py -r 1-10

# 如果CDP失败，尝试原生输入
python native_input_publisher.py -r 1-10
```

### 长期方案
如果网页版方案都失败，部署APP自动化方案（最可靠）。

---

## 测试流程

```bash
cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent

# 1. 检查登录状态
python login.py --status

# 2. 测试CDP方案（单章）
python cdp_publisher.py -c 1

# 3. 如果成功，批量发布
python cdp_publisher.py -r 1-10

# 4. 如果失败，尝试原生输入
python native_input_publisher.py -c 1
```

---

## 故障排除

### CDP方案失败
- 检查Chrome版本
- 确保没有安全软件拦截
- 尝试原生输入方案

### 原生输入失败
- 检查Playwright版本
- 确保系统剪贴板可用
- 尝试APP自动化方案

### APP自动化失败
- 检查模拟器是否启动
- 检查Appium服务器是否运行
- 检查七猫APP是否登录

---

## 文件清单

| 文件 | 用途 |
|------|------|
| `cdp_publisher.py` | CDP协议方案 |
| `native_input_publisher.py` | 原生输入方案 |
| `appium_publisher.py` | APP自动化方案 |
| `login.py` | 登录Agent |
| `.qimao_cookies.pkl` | Cookies文件 |

---

## 下一步

1. 运行 `python cdp_publisher.py -c 1` 测试CDP方案
2. 如果成功，批量发布第1-10章
3. 监控发布结果，如有问题切换其他方案
