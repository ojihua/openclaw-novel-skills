# 七猫小说《天机秘录》发布指南

## 📚 作品信息

- **作品名称**: 天机秘录
- **作者**: 与蝉对话
- **总章节**: 146章
- **总字数**: 约233,000字节 (约77,000中文字)
- **题材**: 算命悬疑

## 📁 章节文件位置

```
/app/working/workspaces/default/active_skills/Novel-Writer-System/output/tianji_milu/
├── chapter_001.txt  # 第1章 天机阁传人
├── chapter_002.txt  # 第2章 离奇命案
├── chapter_003.txt  # 第3章 紫微斗数
├── ...
├── chapter_146.txt  # 第146章 蓬莱阴谋
└── publish_summary.json  # 发布摘要
```

## 🚀 发布方法

### 方法一：使用Web发布Agent（推荐）

```bash
cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent
python web_publisher.py
```

这将打开浏览器并自动导航到七猫作者平台，您可以手动复制粘贴章节内容。

### 方法二：使用最终版发布Agent

```bash
cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent
python publish_final.py
```

**注意**: 需要手动完成滑动验证码。

### 方法三：手动发布

1. 登录七猫小说作者平台: https://zuozhe.qimao.com/
2. 找到作品《天机秘录》
3. 点击"新建章节"
4. 从以下目录复制章节内容:
   ```
   /app/working/workspaces/default/active_skills/Novel-Writer-System/output/tianji_milu/
   ```

## 📋 章节列表

### 前10章
| 章节 | 标题 | 字数 |
|------|------|------|
| 第1章 | 天机阁传人 | 4,901字 |
| 第2章 | 离奇命案 | 5,023字 |
| 第3章 | 紫微斗数 | 5,389字 |
| 第4章 | 命格之谜 | 4,998字 |
| 第5章 | 奇门遁甲 | 4,998字 |
| 第6章 | 阴阳眼 | 4,996字 |
| 第7章 | 前世今生 | 3,564字 |
| 第8章 | 风水煞气 | 2,889字 |
| 第9章 | 六爻占卜 | 1,841字 |
| 第10章 | 天机秘录 | 1,634字 |

### 后10章
| 章节 | 标题 | 字数 |
|------|------|------|
| 第137章 | 蓬莱阴谋 | 1,875字 |
| 第138章 | 蓬莱阴谋 | 1,875字 |
| 第139章 | 蓬莱阴谋 | 1,875字 |
| 第140章 | 蓬莱阴谋 | 1,875字 |
| 第141章 | 蓬莱阴谋 | 1,875字 |
| 第142章 | 蓬莱阴谋 | 1,875字 |
| 第143章 | 蓬莱阴谋 | 1,875字 |
| 第144章 | 蓬莱阴谋 | 1,875字 |
| 第145章 | 蓬莱阴谋 | 1,875字 |
| 第146章 | 蓬莱阴谋 | 1,875字 |

## 🔐 登录信息

- **账号**: 15867209881
- **密码**: lj164599
- **用户名**: 与蝉对话
- **Cookies**: 已保存 (3个)

## ⚠️ 注意事项

1. **滑动验证码**: 登录时可能需要手动完成滑动验证码
2. **章节字数**: 部分章节字数较少，建议合并或补充内容
3. **发布频率**: 建议每天发布3-5章，避免触发平台限制
4. **内容审核**: 发布后需要等待平台审核

## 📊 发布进度跟踪

创建 `publish_progress.json` 文件跟踪发布进度:

```json
{
  "novel_name": "天机秘录",
  "total_chapters": 146,
  "published_chapters": 0,
  "last_published": null,
  "publish_log": []
}
```

## 🛠️ 辅助脚本

### 准备发布数据
```bash
python prepare_bulk_publish.py
```

### 查看章节统计
```bash
python auto_publish_chapters.py
```

## 📞 技术支持

如有问题，请检查:
1. Cookies是否过期 (重新运行登录脚本)
2. 网络连接是否正常
3. 七猫平台是否有更新

---

**最后更新**: 2026-03-21
