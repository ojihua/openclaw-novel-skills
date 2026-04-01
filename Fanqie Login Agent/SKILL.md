---
name: fanqie-login-agent
description: |
  番茄小说作者平台登录Agent。自动化登录番茄小说作家后台，支持抖音/头条账号登录、扫码登录、验证码识别、Session保持等功能。
  触发词：登录番茄、番茄登录、fanqie login
---

# 番茄小说作者平台登录Agent

## 功能

- 自动化登录番茄小说作家后台 (https://fanqienovel.com/)
- 支持抖音账号登录
- 支持头条账号登录
- 支持扫码登录
- 自动识别和处理验证码
- 保持登录Session，支持Cookie持久化
- 支持多账号管理

## 使用方法

```
登录番茄 账号 密码
```

或

```
fanqie login --username 账号 --password 密码
```

或扫码登录：

```
fanqie login --qrcode
```

## 前置要求

1. 番茄小说作者账号（抖音/头条账号）
2. 如开启二次验证，需要准备验证码接收方式

## 安全提示

- 密码将加密存储在本地
- 支持使用环境变量 `FANQIE_USERNAME` 和 `FANQIE_PASSWORD`
