---
name: qidian-login-agent
description: |
  起点中文网作者平台登录Agent。自动化登录起点中文网作者后台，支持账号密码登录、验证码识别、Session保持等功能。
  触发词：登录起点、起点登录、qidian login
---

# 起点中文网作者平台登录Agent

## 功能

- 自动化登录起点中文网作者后台 (https://my.qidian.com/)
- 支持账号密码登录
- 自动识别和处理验证码
- 保持登录Session，支持Cookie持久化
- 支持多账号管理

## 使用方法

```
登录起点 账号 密码
```

或

```
qidian login --username 账号 --password 密码
```

## 前置要求

1. 起点中文网作者账号
2. 如开启二次验证，需要准备验证码接收方式

## 安全提示

- 密码将加密存储在本地
- 支持使用环境变量 `QIDIAN_USERNAME` 和 `QIDIAN_PASSWORD`
