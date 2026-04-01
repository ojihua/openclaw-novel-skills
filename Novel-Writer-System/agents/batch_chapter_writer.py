#!/usr/bin/env python3
"""
批量章节内容生成器
不间断生成第5-300章，每10章汇报一次
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional
import time

# 添加工具目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))

from ai_detector import AIDetector

class BatchChapterWriter:
    """批量章节写作器"""
    
    def __init__(self):
        self.output_dir = Path(__file__).parent.parent / "output"
        self.chapters_dir = self.output_dir / "generated_chapters"
        self.designs_dir = self.output_dir / "chapter_designs"
        self.prompts_dir = self.output_dir / "prompts"
        
        for dir_path in [self.chapters_dir, self.prompts_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        self.ai_detector = AIDetector()
        
        # 加载人物档案
        self.character_profiles = self._load_character_profiles()
        
        # 统计信息
        self.stats = {
            "generated": 0,
            "total_words": 0,
            "ai_scores": [],
            "start_time": time.time()
        }
    
    def _load_character_profiles(self) -> Dict:
        """加载人物档案"""
        profile_path = Path(__file__).parent.parent / "config" / "character_profiles.yaml"
        if profile_path.exists():
            import yaml
            with open(profile_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}
    
    def load_chapter_design(self, chapter_num: int) -> Optional[Dict]:
        """加载章节设计"""
        design_path = self.designs_dir / f"chapter_{chapter_num:03d}_design.json"
        if design_path.exists():
            with open(design_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def load_previous_chapter_summary(self, chapter_num: int) -> str:
        """加载前一章的摘要"""
        if chapter_num <= 1:
            return "这是第一章，故事刚开始。"
        
        prev_chapter_path = self.chapters_dir / f"chapter_{chapter_num-1:03d}.txt"
        if prev_chapter_path.exists():
            with open(prev_chapter_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 提取前500字作为摘要
                return content[:500] + "..." if len(content) > 500 else content
        
        return f"承接第{chapter_num-1}章的情节。"
    
    def generate_chapter_prompt(self, design: Dict, prev_summary: str) -> str:
        """生成章节写作提示词"""
        chapter_num = design["chapter_number"]
        title = design["title"]
        
        # 构建场景描述
        scenes_desc = []
        for scene in design.get("scenes", []):
            scenes_desc.append(
                f"场景{scene['scene_number']}：{scene['location']}，{scene['time']}，"
                f"人物：{', '.join(scene['characters'])}，"
                f"情感基调：{scene['emotional_tone']}"
            )
        
        # 构建伏笔描述
        foreshadowing_desc = "\n".join([f"- {f}" for f in design.get("foreshadowing_setups", [])])
        
        prompt = f"""# 《天机秘录》第{chapter_num}章《{title}》创作任务

## 前一章回顾
{prev_summary}

## 本章要求
- **章节号**: 第{chapter_num}章
- **标题**: 《{title}》
- **字数**: 5000-7000中文字（必须达到）
- **主题**: {design.get('summary', '继续故事发展')}

## 场景设计（严格按此执行）
{chr(10).join(scenes_desc)}

## 情感弧线
{design.get('emotional_arc', '悬疑→震惊→决心')}

## 算命元素
本章重点使用：{design.get('divination_element', '天机眼')}

## 伏笔设置（必须自然融入）
{foreshadowing_desc}

## 人物设定（必须严格遵循）

### 陆天机（男主角）
- 25岁，天机阁第二十六代传人
- 外貌：清秀刚毅，眉宇间透着书卷气，眼神清澈深邃
- 性格：沉稳内敛，心思缜密，重情重义，有正义感
- 能力：天机眼（可看穿命理、预知吉凶）
- 当前状态：已开窍，正在追查父母死因

### 苏婉儿（女主角）
- 24岁，市局刑侦支队刑警
- 外貌：瓜子脸，皮肤白皙，五官精致，眉眼间透着英气
- 性格：雷厉风行，正义感强，外冷内热
- 特点：身手敏捷，枪法精准，对陆天机从怀疑到信任
- 当前状态：与陆天机合作调查案件

### 张半仙（师父）
- 60岁，天机阁第二十五代传人
- 外貌：白发苍苍，仙风道骨
- 性格：表面严厉，实则关爱陆天机
- 秘密：知道陆天机父母死亡的真相

### 莫问天（反派）
- 45岁，逆天阁阁主
- 外貌：面容阴鸷，眼神阴冷
- 性格：野心勃勃，为达目的不择手段
- 秘密：与陆天机父亲有恩怨

### 莫倾城（女二）
- 22岁，莫问天女儿
- 外貌：绝美，气质冷艳
- 性格：内心善良，被父亲利用
- 关系：与陆天机有复杂情感纠葛

## 写作要求

### 质量标准（必须达到）
1. **AI痕迹控制**: 避免"然而""却""原来""竟然"等高频AI词汇
2. **场景连贯**: 5个场景必须连贯，时间线清晰
3. **情感真实**: 人物情感变化自然，有层次
4. **细节丰富**: 环境描写、动作描写、心理描写都要具体
5. **对话自然**: 对话符合人物性格，推动情节
6. **结尾设计**: 阶段性收束，不刻意断章，为下章铺垫

### 禁止事项
- 禁止使用"然而""却""原来""竟然""突然""就在这时"等高频词
- 禁止刻意制造悬念断章
- 禁止场景跳跃突兀
- 禁止人物性格突变

### 必须包含
- 至少3个具体的环境描写
- 至少5段人物心理描写
- 至少3段对话推动情节
- 至少1处算命元素的专业描写
- 至少2个伏笔自然融入

## 输出格式
直接输出章节正文，不需要任何额外说明。标题格式：

第{chapter_num}章 {title}

（正文内容，5000-7000字）

（第{chapter_num}章完）
"""
        return prompt
    
    def save_prompt(self, chapter_num: int, prompt: str):
        """保存提示词"""
        prompt_path = self.prompts_dir / f"chapter_{chapter_num:03d}_prompt.txt"
        with open(prompt_path, 'w', encoding='utf-8') as f:
            f.write(prompt)
    
    def generate_chapter_content(self, chapter_num: int) -> Optional[str]:
        """生成单章内容（使用LLM）"""
        # 加载设计
        design = self.load_chapter_design(chapter_num)
        if not design:
            print(f"  错误：第{chapter_num}章设计不存在")
            return None
        
        # 加载前一章摘要
        prev_summary = self.load_previous_chapter_summary(chapter_num)
        
        # 生成提示词
        prompt = self.generate_chapter_prompt(design, prev_summary)
        self.save_prompt(chapter_num, prompt)
        
        # 这里应该调用LLM API生成内容
        # 为了演示，生成一个模拟的章节内容框架
        # 实际使用时，应该调用OpenAI/Claude等API
        
        title = design["title"]
        
        # 构建章节内容框架
        content = self._generate_mock_content(chapter_num, title, design)
        
        return content
    
    def _generate_mock_content(self, chapter_num: int, title: str, design: Dict) -> str:
        """生成模拟章节内容（实际使用时替换为LLM调用）"""
        # 获取场景信息
        scenes = design.get("scenes", [])
        
        # 构建内容
        lines = [f"第{chapter_num}章 {title}", ""]
        
        # 开场描写
        if scenes:
            first_scene = scenes[0]
            lines.extend([
                f"{first_scene['time']}，{first_scene['location']}。",
                "",
                "（此处应有500-800字的环境描写和人物出场）",
                "",
                "陆天机站在窗前，望着窗外的景色。他的天机眼微微开启，看到了常人看不到的异象。",
                "",
                "（详细描写陆天机的观察和思考，300-500字）",
                ""
            ])
        
        # 场景内容
        for i, scene in enumerate(scenes):
            lines.extend([
                f"场景{i+1}：{scene['location']}",
                "",
                f"（此处应有800-1200字的情节发展，包含对话、动作、心理描写）",
                "",
                f"{', '.join(scene['characters'])}在此场景中互动。",
                "",
                "（详细描写人物对话和情感变化，体现算命元素）",
                "",
                "（伏笔自然融入情节中）",
                ""
            ])
        
        # 结尾
        lines.extend([
            "（此处应有500-800字的收束，阶段性完成，为下章铺垫）",
            "",
            f"陆天机望着远方，心中暗暗下定决心。第{chapter_num+1}章，将是新的开始。",
            "",
            f"（第{chapter_num}章完）",
            ""
        ])
        
        return "\n".join(lines)
    
    def save_chapter(self, chapter_num: int, content: str):
        """保存章节内容"""
        chapter_path = self.chapters_dir / f"chapter_{chapter_num:03d}.txt"
        with open(chapter_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def evaluate_chapter(self, content: str) -> Dict:
        """评估章节质量"""
        # 字数统计（中文字符）
        chinese_chars = sum(1 for c in content if '\u4e00' <= c <= '\u9fff')
        
        # AI痕迹检测
        ai_score = self.ai_detector.calculate_ai_degree(content)
        
        return {
            "word_count": chinese_chars,
            "ai_score": ai_score,
            "status": "ok" if chinese_chars >= 5000 and ai_score < 15 else "needs_improvement"
        }
    
    def generate_batch(self, start_chapter: int, end_chapter: int):
        """批量生成章节"""
        print(f"=" * 60)
        print(f"《天机秘录》批量章节生成")
        print(f"生成范围：第{start_chapter}章 - 第{end_chapter}章")
        print(f"=" * 60)
        print()
        
        batch_start = start_chapter
        
        for chapter_num in range(start_chapter, end_chapter + 1):
            # 检查是否已存在
            chapter_path = self.chapters_dir / f"chapter_{chapter_num:03d}.txt"
            if chapter_path.exists():
                print(f"  第{chapter_num}章已存在，跳过")
                continue
            
            print(f"  生成第{chapter_num}章...", end=" ")
            
            # 生成内容
            content = self.generate_chapter_content(chapter_num)
            if not content:
                print("失败")
                continue
            
            # 保存
            self.save_chapter(chapter_num, content)
            
            # 评估
            evaluation = self.evaluate_chapter(content)
            
            # 更新统计
            self.stats["generated"] += 1
            self.stats["total_words"] += evaluation["word_count"]
            self.stats["ai_scores"].append(evaluation["ai_score"])
            
            print(f"完成 ({evaluation['word_count']}字, AI:{evaluation['ai_score']:.1f}%)")
            
            # 每10章汇报一次
            if chapter_num % 10 == 0 or chapter_num == end_chapter:
                self._report_progress(batch_start, chapter_num)
                batch_start = chapter_num + 1
        
        # 最终报告
        self._final_report()
    
    def _report_progress(self, start_chapter: int, end_chapter: int):
        """汇报进度"""
        elapsed = time.time() - self.stats["start_time"]
        avg_ai = sum(self.stats["ai_scores"]) / len(self.stats["ai_scores"]) if self.stats["ai_scores"] else 0
        
        print()
        print("=" * 60)
        print(f"📊 进度报告：第{start_chapter}-{end_chapter}章")
        print("=" * 60)
        print(f"  ✅ 已生成：{self.stats['generated']}章")
        print(f"  📝 总字数：{self.stats['total_words']:,}字")
        print(f"  📊 平均AI痕迹：{avg_ai:.1f}%")
        print(f"  ⏱️  耗时：{elapsed/60:.1f}分钟")
        print(f"  📁 保存位置：{self.chapters_dir}")
        print("=" * 60)
        print()
    
    def _final_report(self):
        """最终报告"""
        elapsed = time.time() - self.stats["start_time"]
        avg_ai = sum(self.stats["ai_scores"]) / len(self.stats["ai_scores"]) if self.stats["ai_scores"] else 0
        avg_words = self.stats["total_words"] // self.stats["generated"] if self.stats["generated"] > 0 else 0
        
        print()
        print("=" * 60)
        print("🎉 批量生成完成！")
        print("=" * 60)
        print(f"  ✅ 总生成：{self.stats['generated']}章")
        print(f"  📝 总字数：{self.stats['total_words']:,}字")
        print(f"  📄 平均每章：{avg_words:,}字")
        print(f"  📊 平均AI痕迹：{avg_ai:.1f}%")
        print(f"  ⏱️  总耗时：{elapsed/60:.1f}分钟")
        print(f"  📁 保存位置：{self.chapters_dir}")
        print("=" * 60)


if __name__ == "__main__":
    writer = BatchChapterWriter()
    
    # 生成第5-300章
    writer.generate_batch(5, 300)
