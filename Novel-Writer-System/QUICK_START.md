# 小说写作系统 - 快速开始

## 系统已就绪！

多平台小说写作Agent系统已成功创建并测试完成。

## 核心功能

### ✅ 多平台Agent
- **起点中文网Agent** - 3000字/章，快节奏爽文
- **番茄小说Agent** - 2000字/章，轻松甜宠
- **七猫小说Agent** - 2500字/章，打脸逆袭

### ✅ 综合性评分系统（10维度）
1. AI痕迹检测
2. 写作功底
3. 逻辑连贯性
4. 伏笔回收
5. 可读性
6. 市场潜力
7. 人物塑造
8. 情节张力
9. 节奏把控
10. 文笔风格

### ✅ 热门题材分析
- **50个热门题材** - 都市、玄幻、历史、科幻、悬疑
- **10个新兴题材** - 诡异复苏、模拟器流、心声泄露等

## 快速使用

### 1. 运行演示（推荐）
```bash
cd "/app/working/workspaces/default/active_skills/Novel-Writer-System"
python novel_writer_system.py --demo
```
创建3部小说，每部3章，自动生成评分报告。

### 2. 批量创作
```bash
# 创作5部热门题材小说，每部3章
python run_batch_writing.py --count 5 --chapters 3

# 创作3部新兴题材小说
python run_batch_writing.py --count 3 --chapters 3 --emerging

# 创作混合题材
python run_batch_writing.py --count 6 --chapters 2 --mixed
```

### 3. 查看题材
```bash
# 热门题材TOP50
python novel_writer_system.py --list-genres

# 新兴题材TOP10
python novel_writer_system.py --list-emerging

# 获取写作指南
python novel_writer_system.py --guide "诡异复苏"
```

### 4. 评估小说
```bash
python novel_writer_system.py --evaluate /path/to/your/novel.txt
```

## 输出文件

创作完成后，文件保存在：
```
output/
├── qidian/          # 起点小说
├── fanqie/          # 番茄小说
├── qimao/           # 七猫小说
└── market_report.txt # 市场报告
```

每个平台目录包含：
- `chapter_XXX.txt` - 单章文件
- `小说名.txt` - 完整小说
- `evaluation_report.txt` - 评分报告
- `config.json` - 小说配置

## 评分示例

```
综合评分: 74.21
AI痕迹: 6.94%
写作水平: 良好

各维度得分:
- 写作功底: 85/100
- 逻辑连贯: 78/100
- 伏笔回收: 72/100
- 可读性: 80/100
- 市场潜力: 88/100
...
```

## 热门题材TOP10

1. **霸道总裁** (热度: 98)
2. **废材逆袭** (热度: 96)
3. **重生逆袭** (热度: 95)
4. **系统流** (热度: 94)
5. **先婚后爱** (热度: 93) 📈
6. **签到流** (热度: 92) 📈
7. **末世生存** (热度: 91)
8. **替身文学** (热度: 90) 📈
9. **无敌流** (热度: 90)
10. **马甲文** (热度: 88)

## 新兴题材TOP5

1. **诡异复苏** (热度: 92) 📈
2. **模拟器流** (热度: 90) 📈
3. **诡异修仙** (热度: 88) 📈
4. **第四天灾** (热度: 87) 📈
5. **心声泄露** (热度: 86) 📈

## 下一步

1. 运行 `python novel_writer_system.py --demo` 查看效果
2. 使用 `python run_batch_writing.py` 批量创作
3. 查看生成的评分报告，了解改进方向
4. 根据市场报告选择创作方向

## 注意事项

- 当前为示例内容框架，实际使用需接入AI模型
- 评分系统基于文本分析，仅供参考
- 建议结合人工审核进行最终决策

## 文件说明

| 文件 | 说明 |
|------|------|
| `novel_writer_system.py` | 主控制程序 |
| `run_batch_writing.py` | 批量写作脚本 |
| `trend_analyzer.py` | 热门题材分析 |
| `evaluator/novel_evaluator.py` | 评分系统 |
| `agents/` | 各平台Agent |
| `start.sh` | 交互式启动脚本 |

## 系统架构

```
┌─────────────────────────────────────────┐
│         Novel Writer System             │
├─────────────────────────────────────────┤
│  ┌─────────┐ ┌─────────┐ ┌─────────┐  │
│  │  Qidian │ │ Fanqie  │ │  Qimao  │  │
│  │  Agent  │ │  Agent  │ │  Agent  │  │
│  └────┬────┘ └────┬────┘ └────┬────┘  │
│       └─────────────┬─────────────┘    │
│                     ▼                  │
│         ┌──────────────────┐           │
│         │   Base Agent     │           │
│         └──────────────────┘           │
│                     │                  │
│         ┌───────────┼───────────┐      │
│         ▼           ▼           ▼      │
│    ┌────────┐  ┌────────┐  ┌────────┐  │
│    │ Trend  │  │Evaluate│  │ Output │  │
│    │Analyzer│  │  System│  │ Manager│  │
│    └────────┘  └────────┘  └────────┘  │
└─────────────────────────────────────────┘
```

系统已准备就绪，开始创作吧！
