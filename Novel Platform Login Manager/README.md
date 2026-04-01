# 小说平台登录Agent使用说明

## 已创建的平台登录Agent

### 1. 起点中文网登录Agent (Qidian Login Agent)
- **位置**: `/app/working/workspaces/default/active_skills/Qidian Login Agent/`
- **登录方式**: 账号密码登录
- **支持功能**: 自动识别验证码、Session保持、多账号管理

### 2. 番茄小说登录Agent (Fanqie Login Agent)
- **位置**: `/app/working/workspaces/default/active_skills/Fanqie Login Agent/`
- **登录方式**: 
  - 抖音/头条账号密码登录
  - 扫码登录（推荐）
- **支持功能**: 自动识别验证码、Session保持、多账号管理

### 3. 七猫小说登录Agent (Qimao Login Agent)
- **位置**: `/app/working/workspaces/default/active_skills/Qimao Login Agent/`
- **登录方式**: 
  - 手机号+密码登录
  - 手机号+短信验证码登录
- **支持功能**: 自动识别验证码、Session保持、多账号管理

### 4. 小说平台登录管理器 (Novel Platform Login Manager)
- **位置**: `/app/working/workspaces/default/active_skills/Novel Platform Login Manager/`
- **功能**: 统一管理所有小说平台的登录状态

---

## 快速开始

### 方式一：使用管理器（推荐）

```bash
# 进入管理器目录
cd "/app/working/workspaces/default/active_skills/Novel Platform Login Manager"

# 交互式登录
python manager.py

# 登录指定平台
python manager.py login qidian --username 你的账号 --password 你的密码
python manager.py login fanqie --qrcode  # 扫码登录
python manager.py login qimao --phone 手机号 --password 密码

# 批量登录所有平台（需要配置文件）
python manager.py login-all

# 检查登录状态
python manager.py status

# 登出所有平台
python manager.py logout-all
```

### 方式二：直接使用各平台登录脚本

#### 起点中文网
```bash
cd "/app/working/workspaces/default/active_skills/Qidian Login Agent"

# 账号密码登录
python login.py --username 账号 --password 密码

# 检查登录状态
python login.py --check

# 使用有头模式（显示浏览器窗口）
python login.py --username 账号 --password 密码 --headed
```

#### 番茄小说
```bash
cd "/app/working/workspaces/default/active_skills/Fanqie Login Agent"

# 账号密码登录
python login.py --username 手机号 --password 密码

# 扫码登录（推荐）
python login.py --qrcode

# 检查登录状态
python login.py --check
```

#### 七猫小说
```bash
cd "/app/working/workspaces/default/active_skills/Qimao Login Agent"

# 密码登录
python login.py --phone 手机号 --password 密码

# 验证码登录
python login.py --phone 手机号 --sms-code 验证码

# 检查登录状态
python login.py --check
```

---

## 配置文件

创建配置文件 `~/.novel_platforms/config.json` 实现批量登录：

```json
{
  "qidian": {
    "username": "your_qidian_username",
    "password": "your_qidian_password"
  },
  "fanqie": {
    "username": "your_phone_number",
    "password": "your_fanqie_password",
    "login_type": "password"
  },
  "qimao": {
    "phone": "your_phone_number",
    "password": "your_qimao_password",
    "login_type": "password"
  }
}
```

然后运行：
```bash
python manager.py login-all
```

---

## 环境变量

你也可以使用环境变量来存储登录信息：

```bash
# 起点
export QIDIAN_USERNAME="your_username"
export QIDIAN_PASSWORD="your_password"

# 番茄
export FANQIE_USERNAME="your_phone"
export FANQIE_PASSWORD="your_password"

# 七猫
export QIMAO_PHONE="your_phone"
export QIMAO_PASSWORD="your_password"
```

---

## 依赖安装

这些登录Agent需要 `playwright` 库：

```bash
# 安装 playwright
pip install playwright

# 安装浏览器
playwright install chromium
```

---

## 安全提示

1. **密码加密**: 密码会加密存储在本地配置文件中
2. **Session保持**: Cookie和Session信息保存在本地，不会上传到云端
3. **环境变量**: 建议使用环境变量避免在命令行中暴露密码
4. **扫码登录**: 番茄小说推荐使用扫码登录，更加安全

---

## 常见问题

### Q: 登录时出现验证码怎么办？
A: 系统会自动检测验证码，如果检测到验证码，会自动切换到有头模式显示浏览器窗口，你可以手动输入验证码。

### Q: 如何保持长期登录？
A: 登录成功后，系统会自动保存Cookie，下次访问时会自动使用保存的Cookie，无需重新登录。

### Q: 登录状态过期了怎么办？
A: 运行 `python manager.py status` 检查登录状态，如果过期，重新运行登录命令即可。

### Q: 支持其他小说平台吗？
A: 目前支持起点中文网、番茄小说、七猫小说。如果需要支持其他平台，可以基于现有代码扩展。

---

## 技术说明

这些登录Agent使用 Playwright 浏览器自动化框架实现：
- 模拟真实浏览器行为
- 支持JavaScript渲染
- 自动处理动态内容
- 支持验证码识别
- 支持Cookie持久化

---

## 更新日志

### v1.0.0 (2025-03-20)
- 创建起点中文网登录Agent
- 创建番茄小说登录Agent
- 创建七猫小说登录Agent
- 创建统一登录管理器
- 支持账号密码登录
- 支持扫码登录
- 支持验证码登录
- 支持Session保持
