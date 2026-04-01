# Windows桌面自动化部署指南

## 方案概述

使用 **Playwright浏览器自动化 + 人工辅助验证码** 的方案，实现半自动化发布。

## 方案对比

| 方案 | 自动化程度 | 验证码处理 | 可靠性 | 复杂度 |
|------|-----------|-----------|--------|--------|
| **混合方案** (推荐) | 90% | 人工辅助 | 高 | 低 |
| Windows桌面控制 | 100% | 自动 | 中 | 高 |
| APP自动化 | 100% | 无 | 高 | 高 |

## 推荐方案：混合自动化

### 原理
```
自动登录 → 遇到验证码 → 人工完成 → 按回车 → 自动继续 → 自动发布
```

### 优势
- 无需安装模拟器
- 无需复杂配置
- 人工只需处理验证码
- 内容发布完全自动化

---

## 部署步骤

### 1. 环境准备

确保已安装：
- Python 3.8+
- Playwright
- 依赖包

```bash
# 安装依赖
pip install playwright pyperclip
playwright install chromium
```

### 2. 登录七猫（已配置）

当前登录状态：
- 手机号: 15867209881
- Cookies: 有效
- 状态: ✅ 可自动登录

### 3. 运行发布脚本

```bash
cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent

# 发布单章
python hybrid_publisher.py -c 1

# 批量发布
python hybrid_publisher.py -r 1-10
```

### 4. 操作流程

```
1. 脚本自动打开浏览器
2. 自动登录七猫
3. 自动导航到作者后台
4. 【遇到验证码】
5. 在浏览器中手动完成滑动验证码
6. 在终端按回车键继续
7. 脚本自动填写标题和内容
8. 自动点击保存
9. 完成！
```

---

## 文件清单

| 文件 | 说明 |
|------|------|
| `hybrid_publisher.py` | 混合自动化发布脚本 ⭐推荐 |
| `windows_publisher.py` | Windows桌面控制脚本 |
| `app_publisher.py` | APP自动化脚本 |
| `login.py` | 登录模块 |
| `.qimao_cookies.pkl` | Cookies文件 |

---

## 使用方法

### 单章发布
```bash
python hybrid_publisher.py -c 1
```

### 批量发布
```bash
python hybrid_publisher.py -r 1-10
```

### 指定范围
```bash
python hybrid_publisher.py -r 5-15
```

---

## 注意事项

1. **验证码处理**
   - 浏览器会自动弹出
   - 手动完成滑动验证码
   - 在终端按回车键继续

2. **浏览器窗口**
   - 不要最小化浏览器
   - 保持窗口在屏幕内

3. **网络环境**
   - 确保网络稳定
   - 避免频繁操作被封

4. **章节准备**
   - 确保章节文件存在
   - 路径: `Novel-Writer-System/output/generated_chapters/`

---

## 故障排除

### Q1: 无法登录
```bash
# 检查登录状态
python login.py --status

# 如过期，重新登录
python login.py --phone 15867209881
```

### Q2: 找不到作品
- 确保作品《天机秘录》已创建
- 在七猫作者后台手动创建

### Q3: 内容输入失败
- 脚本会自动尝试多种策略
- 如都失败，请检查网络

### Q4: 验证码无法完成
- 确保浏览器窗口可见
- 手动拖动滑块到右侧

---

## 下一步

1. 运行测试：
   ```bash
   python hybrid_publisher.py -c 1
   ```

2. 观察效果，如有问题调整

3. 批量发布剩余章节

---

## 其他方案

如需100%全自动，可考虑：

### 方案A: Windows桌面控制
- 使用 `windows_publisher.py`
- 需要Windows环境
- 自动处理验证码

### 方案B: APP自动化
- 使用 `app_publisher.py`
- 需要Android模拟器
- 无验证码

根据您的环境选择合适的方案。
