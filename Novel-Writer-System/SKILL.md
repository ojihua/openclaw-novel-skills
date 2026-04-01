# Novel Writer System - 多平台小说写作系统

多平台小说写作Agent系统，整合起点中文网、番茄小说、七猫小说三大平台，配备综合性评分系统和热门题材分析。

## 功能特性

### 1. 多平台Agent
- **起点中文网Agent**: 快节奏、爽文、升级流风格
- **番茄小说Agent**: 轻松、甜宠、情感细腻风格
- **七猫小说Agent**: 爽文、打脸、逆袭风格

### 2. 综合性评分系统
多维度评估小说质量：
- **AI痕迹检测**: 检测AI写作痕迹程度
- **写作功底**: 标点、段落、对话、修辞评估
- **逻辑连贯性**: 逻辑连接词、时间线索、因果关系
- **伏笔回收**: 伏笔设置与回收评估
- **可读性**: 句子长度、生僻字、开头吸引力
- **市场潜力**: 标题吸引力、爽点密度、冲突设置
- **人物塑造**: 外貌、心理、动作、对话个性化
- **情节张力**: 转折点、高潮、节奏变化
- **节奏把控**: 详略得当、快慢交替、紧凑度
- **文笔风格**: 词汇丰富度、描写细腻度、情感表达

### 3. 热门题材分析
- **最热门50个题材**: 覆盖都市、玄幻、历史、科幻、悬疑等
- **最新10个新兴题材**: 诡异复苏、模拟器流、心声泄露等
- **题材写作指南**: 针对每个题材的详细写作建议

## 安装

```bash
# 安装依赖
pip install playwright
playwright install chromium
```

## 使用方法

### 1. 运行演示

```bash
cd "/app/working/workspaces/default/active_skills/Novel-Writer-System"
python novel_writer_system.py --demo
```

演示将：
- 创建3部不同平台的小说
- 每部小说写作3个章节
- 对每个章节进行综合评分
- 生成市场分析报告

### 2. 查看热门题材

```bash
# 查看最热门的50个题材
python novel_writer_system.py --list-genres

# 查看最新的10个新兴题材
python novel_writer_system.py --list-emerging
```

### 3. 获取写作指南

```bash
# 获取特定题材的写作指南
python novel_writer_system.py --guide "诡异复苏"
```

### 4. 评估小说

```bash
# 评估小说文件
python novel_writer_system.py --evaluate /path/to/novel.txt
```

### 5. 生成市场报告

```bash
python novel_writer_system.py --report
```

## Python API使用

```python
from novel_writer_system import NovelWriterSystem

# 创建系统
system = NovelWriterSystem()

# 查看热门题材
hot_genres = system.list_hot_genres(10)
print(hot_genres)

# 创建小说
result = system.create_novel(
    platform="qidian",
    title="我的小说",
    genre="都市",
    main_characters=[
        {"name": "主角", "description": "主角描述"}
    ],
    plot_outline=["第一章大纲", "第二章大纲", "第三章大纲"]
)

# 写作章节
write_result = system.write_chapters(
    platform="qidian",
    chapter_count=3,
    evaluate=True
)

# 评估小说
eval_result = system.evaluate_novel("/path/to/novel.txt")
```

## 输出文件结构

```
output/
├── qidian/
│   ├── config.json
│   ├── chapter_001.txt
│   ├── chapter_002.txt
│   ├── chapter_003.txt
│   ├── 小说名.txt
│   └── evaluation_report.txt
├── fanqie/
│   └── ...
├── qimao/
│   └── ...
└── market_report.txt
```

## 各平台特点

### 起点中文网
- **章节字数**: 3000字左右
- **风格**: 快节奏、爽文、升级流
- **更新**: 每天至少1章
- **签约**: 10万字可申请

### 番茄小说
- **章节字数**: 2000字左右
- **风格**: 轻松、甜宠、情感细腻
- **更新**: 每天2-4章
- **签约**: 2万字可申请

### 七猫小说
- **章节字数**: 2500字左右
- **风格**: 爽文、打脸、逆袭
- **更新**: 每天2-4章
- **签约**: 3万字可申请

## 热门题材TOP10

1. **霸道总裁** (热度: 98) - 经典霸总文
2. **废材逆袭** (热度: 96) - 废材变天才
3. **重生逆袭** (热度: 95) - 重生改变命运
4. **系统流** (热度: 94) - 系统辅助升级
5. **先婚后爱** (热度: 93) - 契约到爱情
6. **签到流** (热度: 92) - 签到就变强
7. **末世生存** (热度: 91) - 末世危机求生
8. **替身文学** (热度: 90) - 替身+追妻
9. **无敌流** (热度: 90) - 开局无敌
10. **马甲文** (热度: 88) - 多重身份掉马

## 新兴题材TOP5

1. **诡异复苏** (热度: 92) - 诡异降临，人类求生
2. **模拟器流** (热度: 90) - 人生模拟器
3. **诡异修仙** (热度: 88) - 克苏鲁+修仙
4. **第四天灾** (热度: 87) - 玩家降临异界
5. **心声泄露** (热度: 86) - 心声被听到

## 评分系统说明

### 评分维度
- 总分: 100分
- AI痕迹度: 0-100%（越低越好）
- 写作水平: 大神级/优秀/良好/及格/待提升/需大幅改进

### 各维度权重
- AI痕迹（反向）: 15%
- 写作功底: 15%
- 逻辑连贯: 10%
- 伏笔回收: 10%
- 可读性: 10%
- 市场潜力: 15%
- 人物塑造: 10%
- 情节张力: 10%
- 节奏把控: 5%

## 注意事项

1. 实际写作需要接入AI模型生成内容
2. 当前示例内容为框架，需要替换为真实AI生成
3. 评分系统基于文本分析，仅供参考
4. 建议结合人工审核进行最终决策

## 更新日志

### v1.0.0 (2025-03-20)
- 创建多平台小说写作系统
- 集成起点中文网、番茄小说、七猫小说Agent
- 开发综合性评分系统
- 添加热门题材分析
- 支持批量创作和评分
