---
name: qimao-login-agent
description: |
  七猫小说作者平台登录Agent。自动化登录七猫小说作家后台，支持手机号登录、验证码登录、密码登录、Session保持等功能。
  触发词：登录七猫、七猫登录、qimao login
---

# 七猫小说作者平台登录Agent

## 功能

- 自动化登录七猫小说作家后台 (https://author.qimao.com/)
- 支持手机号+验证码登录
- 支持手机号+密码登录
- 自动识别和处理验证码
- 保持登录Session，支持Cookie持久化
- 支持多账号管理

## 使用方法

手机号+密码登录：
```
登录七猫 手机号 密码
```

或

```
qimao login --phone 手机号 --password 密码
```

手机号+验证码登录：
```
qimao login --phone 手机号 --sms-code 验证码
```

## 前置要求

1. 七猫小说作者账号
2. 已绑定的手机号

## 安全提示

- 密码将加密存储在本地
- 支持使用环境变量 `QIMAO_PHONE` 和 `QIMAO_PASSWORD`
