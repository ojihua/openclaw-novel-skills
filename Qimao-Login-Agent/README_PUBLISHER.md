# 七猫小说发布系统

## 📋 系统概述

本系统包含完整的七猫小说登录和发布功能，支持：
- ✅ 自动登录（使用已保存的cookies）
- ✅ 验证码处理
- ✅ 作者平台访问
- ✅ 小说列表查看
- ✅ 章节发布

## 📁 文件结构

```
Qimao-Login-Agent/
├── login_auto.py              # 自动登录脚本
├── qimao_publisher.py         # 发布Agent v1
├── qimao_publisher_v2.py      # 发布Agent v2
├── qimao_publisher_v3.py      # 发布Agent v3（支持自动验证码）
├── solve_captcha.py           # 验证码解决方案
├── publish_final.py           # 最终版发布Agent
├── .qimao_cookies.pkl         # 登录cookies（二进制）
├── .qimao_config.json         # 登录配置
└── logs/                      # 日志目录
```

## 🔐 登录信息

- **手机号**: 15867209881
- **登录状态**: ✅ 已登录
- **Cookies**: 3个（已保存）
- **登录时间**: 2026-03-21 01:18:51

## 🚀 使用方法

### 1. 快速启动

```bash
cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent
python publish_final.py
```

### 2. 使用步骤

1. **启动脚本**
   ```bash
   python publish_final.py
   ```

2. **处理验证码**
   - 浏览器会自动打开
   - 如果出现滑动验证码，手动拖动橙色滑块到最右侧
   - 按回车键继续

3. **查看小说列表**
   - 系统会自动查找小说
   - 显示找到的小说列表

4. **交互式操作**
   - 选择操作菜单进行后续操作
   - 支持刷新、截图、查找按钮等

### 3. 其他脚本

#### 自动登录
```bash
python login_auto.py --phone 15867209881 --password lj164599
```

#### 查看登录状态
```bash
python -c "
import pickle
import json
from pathlib import Path

config = json.load(open('.qimao_config.json'))
cookies = pickle.load(open('.qimao_cookies.pkl', 'rb'))

print('登录状态: ✓ 已登录')
print(f'手机号: {config[\"phone\"]}')
print(f'登录时间: {config[\"login_time\"]}')
print(f'Cookies: {len(cookies)} 个')
"
```

## 📝 发布章节流程

### 手动发布

1. 运行 `python publish_final.py`
2. 完成验证码
3. 在浏览器中手动操作：
   - 点击小说
   - 点击"发布章节"或"新建章节"
   - 填写章节标题和内容
   - 点击发布

### 半自动发布（v3版本）

```bash
python qimao_publisher_v3.py --publish "小说名称" --chapter-title "章节标题" --content "章节内容"
```

## 🔧 技术说明

### Cookies 格式

```python
[
    {
        'name': 'acw_tc',
        'value': 'xxx...',
        'domain': 'www.qimao.com'
    },
    {
        'name': '_c_WBKFRo',
        'value': 'xxx...',
        'domain': '.qimao.com'
    },
    {
        'name': '_nb_ioWEgULi',
        'value': '',
        'domain': '.qimao.com'
    }
]
```

### 相关URL

- 主站: https://www.qimao.com/
- 作者平台: https://www.qimao.com/author/
- 验证页面: https://www.qimao.com/author/ (带验证码)

## ⚠️ 注意事项

1. **验证码处理**
   - 当前版本需要手动完成滑动验证码
   - 自动验证码解决方案正在优化中

2. **Cookies有效期**
   - Cookies通常有效期为几天到几周
   - 如登录失效，请重新运行登录脚本

3. **浏览器要求**
   - 需要安装 Chromium 浏览器
   - 系统已安装: `/usr/bin/chromium`

4. **网络环境**
   - 需要访问七猫小说网站
   - 某些网络可能需要代理

## 📸 截图示例

系统会生成以下截图：
- `page_*.png` - 页面截图
- `screenshot_*.png` - 手动截图
- `captcha_*.png` - 验证码页面

## 🔍 故障排除

### 无法加载cookies
```bash
# 检查cookies文件是否存在
ls -la .qimao_cookies.pkl

# 重新登录
python login_auto.py --phone 15867209881 --password lj164599
```

### 验证码无法通过
- 手动拖动滑块时保持稳定
- 确保滑块完全滑到最右侧
- 如失败，刷新页面重试

### 找不到小说列表
- 确认账号下已创建小说
- 检查是否已完成所有验证
- 尝试刷新页面

## 📞 支持

如有问题，请检查日志文件：
```bash
tail -f logs/publish_final.log
tail -f logs/login.log
```

## 🎯 后续优化

1. 完善自动验证码解决方案
2. 添加更多平台支持（起点、番茄）
3. 实现全自动章节发布
4. 添加批量发布功能
