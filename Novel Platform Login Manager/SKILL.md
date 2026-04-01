---
name: novel-platform-login-manager
description: |
  小说平台登录管理器。统一管理起点中文网、番茄小说、七猫小说等平台的登录状态，支持批量登录、Session管理、账号切换等功能。
  触发词：小说登录、平台登录、novel login、登录所有平台
---

# 小说平台登录管理器

## 功能

- 统一管理多个小说平台的登录状态
- 支持起点中文网、番茄小说、七猫小说
- 批量登录所有平台
- 检查各平台登录状态
- 账号切换和管理
- Session持久化和自动刷新

## 支持的平台

1. **起点中文网** (qidian)
   - 网址: https://my.qidian.com/
   - 登录方式: 账号密码
   - 支持验证码识别

2. **番茄小说** (fanqie)
   - 网址: https://fanqienovel.com/
   - 登录方式: 抖音/头条账号密码、扫码登录
   - 支持多账号类型

3. **七猫小说** (qimao)
   - 网址: https://author.qimao.com/
   - 登录方式: 手机号+密码、手机号+验证码
   - 支持短信验证码登录

## 使用方法

### 登录单个平台

```bash
# 登录起点
python manager.py login qidian --username 账号 --password 密码

# 登录番茄（账号密码）
python manager.py login fanqie --username 手机号 --password 密码

# 登录番茄（扫码）
python manager.py login fanqie --qrcode

# 登录七猫（密码）
python manager.py login qimao --phone 手机号 --password 密码

# 登录七猫（验证码）
python manager.py login qimao --phone 手机号 --sms-code 验证码
```

### 批量登录所有平台

```bash
# 从配置文件批量登录
python manager.py login-all

# 检查所有平台登录状态
python manager.py status

# 登出所有平台
python manager.py logout-all
```

### 配置文件格式

创建 `~/.novel_platforms/config.json`:

```json
{
  "qidian": {
    "username": "your_username",
    "password": "your_password"
  },
  "fanqie": {
    "username": "your_phone",
    "password": "your_password",
    "login_type": "password"
  },
  "qimao": {
    "phone": "your_phone",
    "password": "your_password",
    "login_type": "password"
  }
}
```

## 环境变量

- `QIDIAN_USERNAME` / `QIDIAN_PASSWORD`: 起点账号
- `FANQIE_USERNAME` / `FANQIE_PASSWORD`: 番茄账号
- `QIMAO_PHONE` / `QIMAO_PASSWORD`: 七猫账号

## 安全提示

- 密码将加密存储在本地
- 支持使用环境变量避免在命令行中暴露密码
- Cookie和Session信息保存在本地，不会上传到云端
