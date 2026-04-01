---
name: zhangzhongyun-login-agent
description: |
  掌中云独立登录Agent。完全独立的登录系统，独立存储cookies和配置，与其他平台互不干涉。
  大型新媒体网络小说平台
  触发词: zhangzhongyun登录、登录zhangzhongyun
---

# 掌中云独立登录Agent

## 特点

- **完全独立**: 独立的配置、独立的cookies、独立的运行环境
- **Session持久化**: 登录后自动生成独立cookies文件
- **状态检查**: 可随时检查登录状态

## 使用方法

### 检查登录状态
```bash
python login.py --status
```

### 登出
```bash
python login.py --logout
```

## 文件结构

```
Zhangzhongyun-Login-Agent/
├── SKILL.md              # 技能说明
├── login.py              # 主登录脚本
├── .zhangzhongyun_cookies.pkl   # 独立cookies文件
├── .zhangzhongyun_config.json   # 独立配置文件
└── logs/                 # 独立日志目录
    └── login.log
```

## 安全说明

- 所有数据存储在本技能目录下，不与其他技能共享
- Cookies独立管理