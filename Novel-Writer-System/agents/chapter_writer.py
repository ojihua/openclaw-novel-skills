#!/usr/bin/env python3
"""
章节写作Agent (Chapter Writer)
负责一次性完成高质量章节创作
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass


@dataclass
class ChapterRequirements:
    """章节要求"""
    chapter_number: int
    title: str
    summary: str
    word_count_target: int  # 15000-18000字节
    scenes: List[Dict]  # 场景列表
    characters: List[str]  # 出场人物
    divination_element: str  # 算命元素
    emotional_arc: str  # 情感弧线
    foreshadowing: List[str]  # 伏笔设置
    prev_chapter_hook: str  # 承接上一章的钩子
    next_chapter_setup: str  # 为下一章铺垫


class ChapterWriter:
    """章节写作Agent"""
    
    def __init__(self):
        self.output_dir = Path(__file__).parent.parent / "output" / "generated_chapters"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载人物档案
        self.character_profiles = self._load_character_profiles()
        
    def _load_character_profiles(self) -> Dict:
        """加载人物档案"""
        profile_path = Path(__file__).parent.parent / "config" / "character_profiles.yaml"
        if profile_path.exists():
            import yaml
            with open(profile_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}
    
    def load_chapter_design(self, chapter_number: int) -> Dict:
        """加载章节设计"""
        design_path = Path(__file__).parent.parent / "output" / "chapter_designs" / f"chapter_{chapter_number:03d}_design.json"
        
        if design_path.exists():
            with open(design_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def get_prev_chapter_summary(self, chapter_number: int) -> str:
        """获取上一章结尾内容"""
        if chapter_number <= 1:
            return "这是第1章，故事开始"
        
        prev_file = self.output_dir / f"chapter_{chapter_number-1:03d}.txt"
        if prev_file.exists():
            with open(prev_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # 提取最后500字作为承接
                return content[-500:] if len(content) > 500 else content
        return ""
    
    def build_writing_prompt(self, chapter_number: int) -> str:
        """构建写作提示词"""
        design = self.load_chapter_design(chapter_number)
        if not design:
            return None
        
        prev_summary = self.get_prev_chapter_summary(chapter_number)
        
        # 构建场景描述
        scenes_desc = []
        for i, scene in enumerate(design.get('scenes', []), 1):
            scenes_desc.append(f"""
### 场景{i}
- 地点：{scene.get('location', '待定')}
- 时间：{scene.get('time', '待定')}
- 人物：{', '.join(scene.get('characters', []))}
- 情感基调：{scene.get('emotional_tone', '待定')}
- 核心情节：{scene.get('summary', '待定')}
""")
        
        # 构建人物描述
        characters_desc = []
        for char_name in design.get('character_focus', []):
            if char_name in self.character_profiles:
                char = self.character_profiles[char_name]
                characters_desc.append(f"""
### {char_name}
- 身份：{char.get('identity', '')}
- 外貌：{char.get('appearance', '')}
- 性格：{char.get('personality', '')}
- 说话风格：{char.get('speaking_style', '')}
""")
        
        prompt = f"""# 《天机秘录》第{chapter_number}章创作任务

## 章节信息
- **章节号**：第{chapter_number}章
- **标题**：{design.get('title', '待定')}
- **字数要求**：15,000-18,000字节（约5,000-6,000中文字）

## 上一章结尾（必须承接）
{prev_summary}

## 本章核心情节
{design.get('summary', '待定')}

## 情感弧线
{design.get('emotional_arc', '待定')}

## 场景设计（共{len(design.get('scenes', []))}个场景）
{''.join(scenes_desc)}

## 出场人物
{''.join(characters_desc)}

## 本章必须包含的算命元素
**{design.get('divination_element', '待定')}**
- 详细描写使用过程
- 算命结果推动情节发展
- 融入悬疑氛围

## 伏笔设置（必须在文中体现）
{chr(10).join(['- ' + f for f in design.get('foreshadowing_setups', [])]) if design.get('foreshadowing_setups') else '- 根据情节自然设置伏笔'}

## 写作要求

### 结构要求
1. **开头**：自然承接上一章，不要刻意重复，直接进入新情节
2. **发展**：按场景顺序推进，每个场景有明确起承转合
3. **高潮**：本章核心冲突的爆发点
4. **结尾**：自然收束本章，同时为下一章铺垫，不要刻意断章

### 内容要求
1. **环境描写**：每个新场景开头300字以上环境描写
2. **人物描写**：人物出场必须有外貌、神态、动作、心理描写
3. **对话**：自然流畅，符合人物性格，推动情节发展
4. **心理描写**：重要决策和情感变化必须有内心独白
5. **细节**：丰富的感官细节（视觉、听觉、嗅觉、触觉）

### 结尾要求（重要！）
- ❌ 不要刻意用一句话结尾
- ❌ 不要突然切断进入下一章
- ❌ 不要强行制造悬念
- ✅ 自然收束本章情节
- ✅ 人物有阶段性收获或变化
- ✅ 为下一章埋下自然过渡
- ✅ 可以是：休息整顿、新的发现、决定行动、情感交流等

### 连贯性要求
- 时间线连续，不要跳跃
- 人物状态连续，符合上一章结尾
- 情节因果清晰，逻辑通顺
- 情感变化有层次，不突兀

### 质量标准
- 总字数：15,000-18,000字节
- AI痕迹词汇：避免"同时"、"尤其"、"明显"、"值得注意的是"等
- 禁止词汇："众所周知"、"综上所述"、"不难发现"等
- 伏笔词汇：使用"不知"、"似乎"、"隐约"、"奇怪"等自然设置伏笔

## 输出格式
直接输出章节正文，格式如下：

第{chapter_number}章 {design.get('title', '待定')}

[正文内容]

（第{chapter_number}章完）

---

请一次性完成本章创作，确保：
1. 字数达标（5,000-6,000中文字）
2. 质量优秀（AI痕迹<10%）
3. 结尾自然（不刻意断章）
4. 连贯流畅（承接上文，铺垫下文）
"""
        
        return prompt
    
    def validate_chapter(self, content: str, chapter_number: int) -> Dict:
        """验证章节质量"""
        # 字数检查
        byte_count = len(content.encode('utf-8'))
        word_estimate = byte_count // 3
        
        # AI痕迹检查
        ai_words = ['同时', '尤其', '明显', '值得注意的是', '众所周知', 
                   '综上所述', '不难发现', '显然', '其实', '某种程度上']
        ai_count = sum(content.count(w) for w in ai_words)
        ai_degree = (ai_count / max(word_estimate, 1)) * 100
        
        # 检查结尾
        ending_patterns = [
            r'\n\n"[^"]{1,50}"\n*\(第\d+章完\)',  # 对话+章完
            r'\n\n[^\n]{1,100}\n*\(第\d+章完\)',  # 叙述+章完
        ]
        
        has_proper_ending = any(re.search(p, content) for p in ending_patterns)
        
        # 检查场景数（通过环境描写判断）
        scene_markers = ['晨光', '阳光', '月光', '夜色', '清晨', '黄昏', '正午', '黎明']
        scene_count = sum(content.count(m) for m in scene_markers)
        
        return {
            'byte_count': byte_count,
            'word_estimate': word_estimate,
            'ai_degree': ai_degree,
            'ai_count': ai_count,
            'has_proper_ending': has_proper_ending,
            'scene_count': scene_count,
            'is_valid': word_estimate >= 5000 and ai_degree < 10
        }
    
    def write_chapter(self, chapter_number: int, content: str) -> Tuple[bool, str]:
        """写入章节并验证"""
        # 验证
        validation = self.validate_chapter(content, chapter_number)
        
        if not validation['is_valid']:
            issues = []
            if validation['word_estimate'] < 5000:
                issues.append(f"字数不足：{validation['word_estimate']}字（目标5000+）")
            if validation['ai_degree'] >= 10:
                issues.append(f"AI痕迹过高：{validation['ai_degree']:.1f}%")
            return False, "; ".join(issues)
        
        # 写入文件
        output_file = self.output_dir / f"chapter_{chapter_number:03d}.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return True, f"章节已保存：{output_file}"


if __name__ == "__main__":
    writer = ChapterWriter()
    
    # 生成第4章提示词
    prompt = writer.build_writing_prompt(4)
    if prompt:
        print(prompt)
    else:
        print("未找到第4章设计")
