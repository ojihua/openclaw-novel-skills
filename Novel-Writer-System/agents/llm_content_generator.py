#!/usr/bin/env python3
"""
智能内容生成器 (LLM Content Generator)
使用大模型生成高质量小说内容
"""

import json
import os
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class GeneratedChapter:
    """生成的章节"""
    chapter_number: int
    title: str
    content: str
    word_count: int
    ai_degree: float
    quality_score: float


class LLMContentGenerator:
    """大模型内容生成器"""
    
    def __init__(self):
        self.output_dir = Path(__file__).parent.parent / "output" / "generated_chapters"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def load_chapter_design(self, chapter_number: int) -> Dict:
        """加载章节设计"""
        design_path = Path(__file__).parent.parent / "output" / "chapter_designs" / f"chapter_{chapter_number:03d}_design.json"
        
        if design_path.exists():
            with open(design_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def load_character_profiles(self) -> Dict:
        """加载人物档案"""
        profile_path = Path(__file__).parent.parent / "config" / "character_profiles.yaml"
        if profile_path.exists():
            import yaml
            with open(profile_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}
    
    def build_prompt(self, chapter_design: Dict, character_profiles: Dict) -> str:
        """
        构建生成提示词
        
        这个提示词会被发送给大模型，用于生成高质量章节内容
        """
        chapter_num = chapter_design["chapter_number"]
        title = chapter_design["title"]
        scenes = chapter_design["scenes"]
        conflicts = chapter_design["conflicts"]
        suspenses = chapter_design["suspenses"]
        divination = chapter_design.get("divination_element", "紫微斗数")
        cliffhanger = chapter_design.get("cliffhanger", "突然出现的神秘人物")
        
        # 获取人物信息
        characters_info = []
        for char_name in chapter_design.get("character_focus", []):
            char_data = self._get_character_info(char_name, character_profiles)
            if char_data:
                characters_info.append(char_data)
        
        prompt = f"""请创作《天机秘录》第{chapter_num}章：{title}

## 作品设定
- 题材：算命悬疑小说
- 风格：悬疑紧张，情感深沉，正邪对立激烈
- 目标读者：喜欢悬疑、算命、玄幻的读者

## 主要人物
"""
        
        for char_info in characters_info:
            prompt += f"\n### {char_info['name']}"
            prompt += f"\n- 身份：{char_info.get('title', '')}"
            prompt += f"\n- 外貌：{char_info.get('appearance', {}).get('face', '')}"
            prompt += f"\n- 性格：{', '.join(char_info.get('personality', {}).get('traits', [])[:2])}"
            prompt += f"\n- 说话风格：{char_info.get('speech_pattern', {}).get('style', '')}"
        
        prompt += f"""

## 本章场景设计
"""
        for i, scene in enumerate(scenes, 1):
            prompt += f"\n### 场景{i}"
            prompt += f"\n- 地点：{scene['location']}"
            prompt += f"\n- 时间：{scene['time']}"
            prompt += f"\n- 人物：{', '.join(scene['characters'])}"
            prompt += f"\n- 情感基调：{scene['emotional_tone']}"
        
        if conflicts:
            prompt += f"""

## 冲突设计
- 类型：{conflicts[0]['conflict_type']}
- 发展：{conflicts[0]['setup']} -> {conflicts[0]['escalation']} -> {conflicts[0]['climax']} -> {conflicts[0]['resolution']}
"""
        
        if suspenses:
            prompt += f"""

## 悬念设计
- 类型：{suspenses[0]['suspense_type']}
- 设置：{suspenses[0]['setup']}
"""
        
        # 伏笔
        setups = chapter_design.get("foreshadowing_setups", [])
        resolutions = chapter_design.get("foreshadowing_resolutions", [])
        
        if setups:
            prompt += f"""

## 伏笔设置（必须在文中体现）
"""
            for fs in setups:
                prompt += f"\n- {fs['description']}"
        
        if resolutions:
            prompt += f"""

## 伏笔回收（必须在文中体现）
"""
            for fs in resolutions:
                prompt += f"\n- 原来{fs['description']}"
        
        prompt += f"""

## 算命元素
本章必须包含：{divination}
- 详细描写该算命术的使用过程
- 展现算命结果对情节的推动作用
- 融入悬疑氛围

## 写作要求

### 字数要求
- 总字数：15,000-18,000字节（约5,000-6,000中文字）
- 每个场景不少于3,000字节

### 内容要求
1. **环境描写**：每个新场景必须有详细的环境描写（300字以上）
2. **人物描写**：人物出场必须有外貌、神态、动作描写
3. **心理描写**：重要决策和情感变化必须有心理描写
4. **对话要求**：对话要符合人物性格，避免模板化
5. **情节推进**：节奏紧凑，冲突明确，悬念迭起
6. **伏笔设置**：使用"不知"、"奇怪"、"似乎"等词汇设置伏笔
7. **伏笔回收**：使用"原来"、"竟然"、"没想到"等词汇回收伏笔

### 禁止使用的AI痕迹词汇
- 值得注意的是、需要指出的是、不得不说
- 众所周知、从某种意义上说、不可否认的是
- 总而言之、综上所述、由此可见
- 显然、事实上、实际上、其实
- 不难发现、不难看出、毫无疑问

### 章节结构
1. 开篇环境描写（引入场景）
2. 人物出场描写（外貌+动作+心理）
3. 情节推进（冲突+悬念）
4. 算命元素融入（详细描写）
5. 高潮或转折
6. 悬念钩子（结尾）

### 结尾要求
以"{cliffhanger}"作为结尾，制造悬念，吸引读者继续阅读。

## 输出格式
直接输出章节正文，格式如下：

第{chapter_num}章 {title}

[正文内容]

（第{chapter_num}章完）

请开始创作：
"""
        
        return prompt
    
    def _get_character_info(self, char_name: str, profiles: Dict) -> Dict:
        """获取人物信息"""
        characters = profiles.get("characters", {})
        for key, char in characters.items():
            if char.get("name") == char_name:
                return char
        return None
    
    def save_prompt(self, chapter_number: int, prompt: str):
        """保存提示词"""
        prompt_dir = Path(__file__).parent.parent / "output" / "prompts"
        prompt_dir.mkdir(parents=True, exist_ok=True)
        
        prompt_file = prompt_dir / f"chapter_{chapter_number:03d}_prompt.txt"
        with open(prompt_file, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        print(f"✓ 提示词已保存: {prompt_file}")
        return prompt_file
    
    def generate_chapter(self, chapter_number: int) -> Dict:
        """
        生成章节
        
        返回包含提示词的字典，实际内容由大模型生成
        """
        print(f"\n{'='*70}")
        print(f"准备生成第{chapter_number}章")
        print(f"{'='*70}")
        
        # 加载章节设计
        design = self.load_chapter_design(chapter_number)
        if not design:
            print(f"✗ 第{chapter_number}章设计不存在")
            return None
        
        # 加载人物档案
        character_profiles = self.load_character_profiles()
        
        # 构建提示词
        prompt = self.build_prompt(design, character_profiles)
        
        # 保存提示词
        prompt_file = self.save_prompt(chapter_number, prompt)
        
        print(f"\n✓ 第{chapter_number}章准备完成")
        print(f"  - 标题: {design['title']}")
        print(f"  - 场景: {len(design['scenes'])} 个")
        print(f"  - 提示词长度: {len(prompt)} 字符")
        print(f"  - 提示词文件: {prompt_file}")
        
        return {
            "chapter_number": chapter_number,
            "title": design["title"],
            "prompt": prompt,
            "prompt_file": str(prompt_file),
            "design": design
        }
    
    def generate_batch(self, start: int, end: int) -> List[Dict]:
        """批量生成章节提示词"""
        results = []
        
        print(f"\n{'='*70}")
        print(f"批量生成第{start}-{end}章")
        print(f"{'='*70}")
        
        for i in range(start, end + 1):
            result = self.generate_chapter(i)
            if result:
                results.append(result)
        
        print(f"\n{'='*70}")
        print(f"批量生成完成")
        print(f"{'='*70}")
        print(f"共生成 {len(results)} 章的提示词")
        
        return results
    
    def create_generation_script(self, chapters: List[Dict], output_file: Path):
        """创建批量生成脚本"""
        script = """#!/bin/bash
# 《天机秘录》批量生成脚本
# 使用大模型生成章节内容

echo "========================================"
echo "《天机秘录》章节批量生成"
echo "========================================"
echo ""

"""
        
        for ch in chapters:
            script += f"""
echo "正在生成第{ch['chapter_number']}章: {ch['title']}..."
# 请将以下内容发送给大模型，并将结果保存到对应文件
echo "提示词文件: {ch['prompt_file']}"
echo "目标文件: output/generated_chapters/chapter_{ch['chapter_number']:03d}.txt"
echo ""
"""
        
        script += """
echo "========================================"
echo "生成任务准备完成"
echo "========================================"
echo ""
echo "使用方法:"
echo "1. 打开每个提示词文件"
echo "2. 将内容发送给大模型（如Claude、GPT等）"
echo "3. 将生成的内容保存到对应章节文件"
echo ""
"""
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(script)
        
        # 添加执行权限
        os.chmod(output_file, 0o755)
        
        print(f"✓ 生成脚本已保存: {output_file}")


def main():
    """测试智能内容生成器"""
    generator = LLMContentGenerator()
    
    # 生成第1章
    result = generator.generate_chapter(1)
    
    if result:
        print("\n" + "="*70)
        print("提示词预览（前500字符）:")
        print("="*70)
        print(result["prompt"][:500] + "...")
        
        # 批量生成前3章
        print("\n" + "="*70)
        print("批量生成第1-3章")
        print("="*70)
        
        batch_results = generator.generate_batch(1, 3)
        
        # 创建批量生成脚本
        script_path = Path(__file__).parent.parent / "output" / "generate_chapters.sh"
        generator.create_generation_script(batch_results, script_path)


if __name__ == '__main__':
    main()
