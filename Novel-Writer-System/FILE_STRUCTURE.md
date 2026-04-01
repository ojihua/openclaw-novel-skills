# 《天机秘录》文件管理规范

## 📁 目录结构

```
Novel-Writer-System/
├── agents/                    # Agent代码
│   ├── chapter_writer.py     # 章节写作Agent
│   ├── outline_planner.py    # 大纲规划Agent
│   ├── chapter_designer.py   # 章节设计Agent
│   └── llm_content_generator.py  # 内容生成Agent
├── config/                    # 配置文件
│   ├── character_profiles.yaml    # 人物档案
│   └── quality_standards.yaml     # 质量标准
├── output/                    # 输出目录
│   ├── chapter_designs/      # 章节设计（JSON）
│   ├── generated_chapters/   # 生成的章节（TXT）
│   ├── prompts/              # 提示词（TXT）
│   ├── tianji_milu/          # 《天机秘录》完整版本
│   ├── story_outline.json    # 故事大纲
│   └── market_report.txt     # 市场分析报告
└── [各种文档].md             # 项目文档
```

---

## 📄 文件类型说明

### 1. 大纲和故事梗概

**文件**: `output/story_outline.json`

**内容**: 整体故事大纲，包含：
- 作品基本信息（标题、题材、总章节）
- 故事梗概
- 8大篇章结构
- 38个伏笔设计
- 人物关系图

**格式**: JSON

**示例**:
```json
{
  "title": "天机秘录",
  "genre": "算命悬疑",
  "total_chapters": 300,
  "summary": "...",
  "arcs": [...],
  "foreshadowings": [...]
}
```

---

### 2. 章节设计

**文件**: `output/chapter_designs/chapter_XXX_design.json`

**内容**: 单个章节的详细设计，包含：
- 章节号和标题
- 核心情节摘要
- 5个场景设计（地点、时间、人物、情感基调）
- 伏笔设置
- 结尾设计
- 与下一章的连接

**格式**: JSON

**示例**:
```json
{
  "chapter_number": 1,
  "title": "天机阁传人",
  "summary": "...",
  "word_count_target": 18000,
  "emotional_arc": "平静->期待->震惊->决心",
  "scenes": [...],
  "foreshadowing_setups": [...],
  "ending_type": "阶段性收束"
}
```

---

### 3. 章节具体内容

**文件**: `output/generated_chapters/chapter_XXX.txt`

**内容**: 章节的完整正文

**格式**: 纯文本

**规范**:
- 标题格式：`第X章 标题`
- 结尾格式：`（第X章完）`
- 字数：5,000-7,000中文字
- AI痕迹：<10%

**示例**:
```
第1章 天机阁传人

[正文内容...]

（第1章完）
```

---

### 4. 人物档案

**文件**: `config/character_profiles.yaml`

**内容**: 所有人物的详细档案

**格式**: YAML

**示例**:
```yaml
characters:
  陆天机:
    identity: "天机阁第二十六代传人"
    appearance: "面容清秀，左眼重瞳"
    personality: "聪明睿智，重情重义"
    speaking_style: "沉稳有度"
```

---

### 5. 提示词

**文件**: `output/prompts/chapter_XXX_prompt.txt`

**内容**: 用于生成章节的详细提示词

**格式**: Markdown

---

### 6. 项目文档

**文件**: `*.md`

**内容**: 各种项目文档

| 文件名 | 内容 |
|--------|------|
| `README.md` | 项目说明 |
| `SKILL.md` | Skill使用说明 |
| `STORY_OUTLINE_COMPLETE.md` | 完整大纲文档 |
| `WORKFLOW.md` | 工作流程 |
| `CHAPTER_XXX_REPORT.md` | 单章生成报告 |
| `FILE_STRUCTURE.md` | 本文件 |

---

## 🔄 工作流程

### 创作流程

```
1. 大纲规划 (outline_planner.py)
   ↓ 生成 story_outline.json
2. 章节设计 (chapter_designer.py)
   ↓ 生成 chapter_XXX_design.json
3. 生成提示词 (llm_content_generator.py)
   ↓ 生成 chapter_XXX_prompt.txt
4. 写作章节 (chapter_writer.py)
   ↓ 生成 chapter_XXX.txt
5. 质量检测 (ai_detector.py)
   ↓ 生成 CHAPTER_XXX_REPORT.md
6. 合并发布
   ↓ 生成 天机秘录.txt
```

### 文件依赖关系

```
story_outline.json
    ↓
chapter_XXX_design.json
    ↓
chapter_XXX_prompt.txt
    ↓
chapter_XXX.txt
    ↓
CHAPTER_XXX_REPORT.md
```

---

## 📝 命名规范

### 章节文件
- 设计：`chapter_XXX_design.json` (XXX = 001, 002, ...)
- 内容：`chapter_XXX.txt`
- 提示词：`chapter_XXX_prompt.txt`
- 报告：`CHAPTER_XXX_REPORT.md`

### 文档文件
- 使用大写字母
- 用下划线分隔单词
- 例如：`STORY_OUTLINE_COMPLETE.md`

---

## 🎯 质量标准

### 章节内容标准
- 字数：5,000-7,000中文字
- AI痕迹：<10%
- 场景：3-5个
- 伏笔：2-4个
- 结尾：自然收束，不刻意断章

### 文件完整性检查
```bash
# 检查章节设计是否完整
ls output/chapter_designs/chapter_*.json | wc -l

# 检查章节内容是否生成
ls output/generated_chapters/chapter_*.txt | wc -l

# 检查提示词是否生成
ls output/prompts/chapter_*.txt | wc -l
```

---

## 💾 备份策略

### 自动备份
- 每生成10章自动备份
- 备份目录：`backup/chapters_batch_XXX/`

### 手动备份
```bash
# 备份当前进度
cp -r output/generated_chapters backup/chapters_$(date +%Y%m%d)

# 备份完整项目
tar -czvf tianji_milu_backup_$(date +%Y%m%d).tar.gz Novel-Writer-System/
```

---

## 🔍 快速查找

### 查找特定章节
```bash
# 查找第10章设计
cat output/chapter_designs/chapter_010_design.json

# 查找第10章内容
cat output/generated_chapters/chapter_010.txt

# 查找第10章提示词
cat output/prompts/chapter_010_prompt.txt
```

### 查找特定内容
```bash
# 在所有章节中查找关键词
grep -r "莫问天" output/generated_chapters/

# 查找包含特定伏笔的章节
grep -l "玉佩" output/chapter_designs/*.json
```

---

## 📊 当前进度

### 已完成
- ✅ 大纲规划: `story_outline.json`
- ✅ 人物档案: `character_profiles.yaml`
- ✅ 章节设计: 1-10章, 50章
- ✅ 章节内容: 1-4章（新标准）
- ✅ 提示词: 1-10章

### 进行中
- 🔄 重写第2-3章（按新标准）
- 🔄 生成第5-10章

### 待完成
- ⏳ 生成第11-50章
- ⏳ 生成第51-300章

---

## 🚀 使用建议

1. **先读大纲**: 查看 `STORY_OUTLINE_COMPLETE.md` 了解整体故事
2. **查看设计**: 查看 `chapter_XXX_design.json` 了解单章结构
3. **阅读内容**: 查看 `chapter_XXX.txt` 阅读正文
4. **检查报告**: 查看 `CHAPTER_XXX_REPORT.md` 了解质量

---

## 📞 问题排查

### 常见问题

**Q: 章节设计文件损坏怎么办？**
A: 从备份恢复，或重新运行 `chapter_designer.py`

**Q: 章节内容字数不够怎么办？**
A: 检查 `chapter_writer.py` 的提示词，增加场景描述要求

**Q: AI痕迹过高怎么办？**
A: 使用 `ai_detector.py` 自动优化，或手动替换AI词汇

**Q: 如何确保章节连贯性？**
A: 每章开头查看上一章结尾，确保时间线和人物状态连续

---

**最后更新**: 2026-03-21
