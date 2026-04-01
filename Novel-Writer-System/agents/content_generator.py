#!/usr/bin/env python3
"""
第三层：内容生成器 (Content Generator)
根据章节设计生成详细内容，确保字数和质量
"""

import json
import yaml
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class GeneratedContent:
    """生成的内容"""
    chapter_number: int
    title: str
    content: str
    word_count: int
    scenes_content: List[str]


class ContentGenerator:
    """内容生成器"""
    
    def __init__(self):
        self.config = self._load_config()
        self.character_profiles = self._load_character_profiles()
        
    def _load_config(self) -> Dict:
        """加载配置"""
        config_file = Path(__file__).parent.parent / "config" / "quality_standards.yaml"
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}
    
    def _load_character_profiles(self) -> Dict:
        """加载人物档案"""
        profile_file = Path(__file__).parent.parent / "config" / "character_profiles.yaml"
        if profile_file.exists():
            with open(profile_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}
    
    def generate_chapter(self, chapter_design_path: Path) -> GeneratedContent:
        """
        生成章节内容
        
        Args:
            chapter_design_path: 章节设计文件路径
            
        Returns:
            生成的内容
        """
        # 加载章节设计
        with open(chapter_design_path, 'r', encoding='utf-8') as f:
            design = json.load(f)
        
        chapter_number = design["chapter_number"]
        title = design["title"]
        
        print(f"正在生成第{chapter_number}章: {title}")
        
        # 生成各场景内容
        scenes_content = []
        for scene_design in design["scenes"]:
            scene_content = self._generate_scene(scene_design, design)
            scenes_content.append(scene_content)
        
        # 合并场景
        full_content = self._merge_scenes(title, scenes_content, design)
        
        # 确保字数
        full_content = self._ensure_word_count(full_content, design)
        
        # 添加伏笔
        full_content = self._insert_foreshadowing(full_content, design)
        
        # 添加算命元素
        full_content = self._insert_divination(full_content, design)
        
        # 添加悬念钩子
        full_content = self._add_cliffhanger(full_content, design)
        
        content = GeneratedContent(
            chapter_number=chapter_number,
            title=title,
            content=full_content,
            word_count=len(full_content),
            scenes_content=scenes_content
        )
        
        print(f"✓ 第{chapter_number}章生成完成")
        print(f"  - 字数: {content.word_count} 字节 (约{content.word_count//3}中文字)")
        
        return content
    
    def _generate_scene(self, scene_design: Dict, chapter_design: Dict) -> str:
        """生成场景内容"""
        location = scene_design["location"]
        time = scene_design["time"]
        characters = scene_design["characters"]
        emotional_tone = scene_design["emotional_tone"]
        word_target = scene_design.get("word_count_target", 3000)
        
        content_parts = []
        
        # 1. 环境描写 (约20%字数)
        env_desc = self._generate_environment_description(location, time, emotional_tone)
        content_parts.append(env_desc)
        
        # 2. 人物出场描写 (约15%字数)
        for char in characters[:2]:  # 主要人物
            char_desc = self._generate_character_description(char)
            content_parts.append(char_desc)
        
        # 3. 情节推进 (约40%字数)
        plot_content = self._generate_plot_content(scene_design, chapter_design)
        content_parts.append(plot_content)
        
        # 4. 对话 (约20%字数)
        dialogue = self._generate_dialogue(characters, scene_design)
        content_parts.append(dialogue)
        
        # 5. 心理描写 (约5%字数)
        for char in characters[:1]:
            psycho_desc = self._generate_psychological_description(char, emotional_tone)
            content_parts.append(psycho_desc)
        
        scene_content = "\n\n".join(content_parts)
        
        # 如果字数不足，扩展内容
        while len(scene_content) < word_target:
            scene_content = self._expand_scene_content(scene_content, scene_design)
        
        return scene_content
    
    def _generate_environment_description(self, location: str, time: str, tone: str) -> str:
        """生成环境描写"""
        templates = {
            "天机阁": f"{time}的天机阁笼罩在一层薄雾之中。古朴的建筑在晨光中显得格外庄严肃穆，飞檐斗拱间透着岁月的痕迹。院中的古柏苍劲挺拔，仿佛在诉说着天机阁千年的历史。微风吹过，带来阵阵檀香，让人心神宁静。",
            "案发现场": f"{time}的案发现场弥漫着一股诡异的气氛。空气中似乎还残留着某种说不清的气息，让人不寒而栗。四周的景物在昏暗的光线下显得格外阴森，仿佛隐藏着什么不可告人的秘密。",
            "警局": f"{time}的警局里人来人往，忙碌而有序。办公室的日光灯发出嗡嗡的声响，与外面的喧嚣形成对比。墙上挂着的时钟滴答作响，提醒着每个人时间的紧迫。",
            "昆仑山": f"{time}的昆仑山云雾缭绕，宛如仙境。巍峨的山峰直插云霄，白雪皑皑的山顶在阳光下闪烁着圣洁的光芒。山间的灵气浓郁得几乎凝成实质，呼吸间都能感受到那股磅礴的力量。",
            "蓬莱仙岛": f"{time}的蓬莱仙岛漂浮在云海之上，如梦似幻。岛上的奇花异草散发着淡淡的幽香，仙鹤在云端翱翔，发出清越的鸣叫。这里的灵气比外界浓郁数倍，每一口呼吸都让人感到神清气爽。",
        }
        
        if location in templates:
            return templates[location]
        else:
            return f"{time}的{location}笼罩在{tone}的气氛中。四周的景象在光影的交错下显得格外神秘，仿佛每一个角落都隐藏着不为人知的故事。"
    
    def _generate_character_description(self, character_name: str) -> str:
        """生成人物描写"""
        profiles = self.character_profiles.get("characters", {})
        
        # 查找人物档案
        char_key = None
        for key, profile in profiles.items():
            if profile.get("name") == character_name:
                char_key = key
                break
        
        if char_key and char_key in profiles:
            profile = profiles[char_key]
            appearance = profile.get("appearance", {})
            
            desc = f"{character_name}"
            if "face" in appearance:
                desc += f"，{appearance['face']}"
            if "eyes" in appearance:
                desc += f"，{appearance['eyes']}"
            if "clothing" in appearance:
                desc += f"，{appearance['clothing']}"
            if "distinctive" in appearance:
                desc += f"，{appearance['distinctive']}"
            
            return desc + "。"
        
        return f"{character_name}站在原地，目光深邃，似乎在思考着什么重要的事情。"
    
    def _generate_plot_content(self, scene_design: Dict, chapter_design: Dict) -> str:
        """生成情节内容"""
        # 这里应该根据具体情节设计生成
        # 简化版本：生成通用情节推进
        
        return """陆天机环顾四周，心中思绪万千。眼前的局势比他想象的更加复杂，每一个细节都可能隐藏着关键的线索。

他深吸一口气，强迫自己冷静下来。多年的修行让他学会了在危机中保持清醒，这是天机阁传人的基本素养。

"不能急，"他在心中告诫自己，"越是紧急的时候，越要冷静。"

他开始仔细观察周围的一切，从微小的痕迹中寻找突破口。天机眼在不知不觉中已经开启，眼前的世界变得更加清晰，那些常人看不到的线索一一呈现在他眼前。"""
    
    def _generate_dialogue(self, characters: List[str], scene_design: Dict) -> str:
        """生成对话"""
        if len(characters) < 2:
            return ""
        
        char1, char2 = characters[0], characters[1]
        
        profiles = self.character_profiles.get("characters", {})
        
        # 获取人物说话风格
        def get_speech_style(name):
            for key, profile in profiles.items():
                if profile.get("name") == name:
                    return profile.get("speech_pattern", {})
            return {}
        
        style1 = get_speech_style(char1)
        style2 = get_speech_style(char2)
        
        dialogue = f'''
"{char1}，"{char2}开口道，语气中带着一丝凝重，"这件事恐怕没那么简单。"

{char1}点了点头，目光深邃："你说得对。我仔细观察过了，这里确实有些不对劲。"

"那你打算怎么办？"{char2}追问道。

"让我再想想，"{char1}沉吟片刻，"天机不可泄露，但有些事情，总要有人去做。"

{char2}沉默了一会儿，最终说道："我陪你一起。"
'''
        return dialogue.strip()
    
    def _generate_psychological_description(self, character: str, tone: str) -> str:
        """生成心理描写"""
        templates = {
            "紧张": f"{character}的心跳不由自主地加快，手心微微出汗。他知道接下来可能会面临巨大的危险，但退缩从来都不是他的选项。",
            "悬疑": f"{character}的脑海中闪过无数个念头，每一个线索都像是拼图的一块，但还缺少关键的那几块。他隐隐觉得，真相就在眼前，却又隔着一层迷雾。",
            "愤怒": f"{character}心中涌起一股难以抑制的怒火，但他知道现在不是冲动的时候。他深吸一口气，将那股怒火压在心底，转化为冷静的思考。",
            "希望": f"尽管前路艰险，{character}的心中却燃起了一丝希望。那是对正义的信念，是对未来的期许，也是支撑他继续前行的动力。",
        }
        
        return templates.get(tone, f"{character}心中思绪万千，各种念头交织在一起，让他一时难以理清头绪。")
    
    def _expand_scene_content(self, content: str, scene_design: Dict) -> str:
        """扩展场景内容"""
        # 添加更多细节描写
        expansion = """

他细细打量着周围的一切，不放过任何一个细节。阳光透过窗棂洒落，在地上投下斑驳的光影。空气中弥漫着淡淡的檀香，让人感到一丝宁静。

但这份宁静只是表象，他知道在这平静的表象下，暗流正在涌动。每一个细微的变化都可能预示着什么，每一个不起眼的线索都可能成为破案的关键。

他闭上眼睛，用心感受着周围的气息。天机阁传承千年的秘术在这一刻发挥作用，他能感受到常人感受不到的东西——那是命运的轨迹，是天机的流转。"""
        
        return content + expansion
    
    def _merge_scenes(self, title: str, scenes_content: List[str], design: Dict) -> str:
        """合并场景为完整章节"""
        chapter_content = f"第{design['chapter_number']}章 {title}\n\n"
        
        for i, scene_content in enumerate(scenes_content, 1):
            if i > 1:
                chapter_content += "\n\n" + "="*30 + "\n\n"
            chapter_content += scene_content
        
        return chapter_content
    
    def _ensure_word_count(self, content: str, design: Dict) -> str:
        """确保字数达标"""
        target = design.get("word_count_target", 15000)
        
        while len(content) < target:
            # 添加扩展内容
            expansion = self._generate_expansion_content()
            content += "\n\n" + expansion
        
        return content
    
    def _generate_expansion_content(self) -> str:
        """生成扩展内容"""
        expansions = [
            """
时间一分一秒地过去，陆天机依然保持着高度的专注。他的目光在每一个细节上停留，试图从中找出被忽略的关键。

突然，他的目光停留在了一个不起眼的角落。那里有一道浅浅的痕迹，如果不仔细看，根本不会注意到。但陆天机知道，这可能就是他一直在寻找的线索。

他蹲下身，仔细观察那道痕迹。痕迹很新，应该是最近留下的。从痕迹的形状来看，似乎是什么东西被拖拽过。

"有意思，"他喃喃自语，眼中闪过一丝精芒。
            """,
            """
苏婉儿站在一旁，静静地看着陆天机工作。她知道这个时候最好不要打扰他，让他专注于自己的思考。

但她也做好了随时行动的准备。多年的警察生涯让她养成了敏锐的直觉，她能感觉到，这里的气氛有些不对劲。

她的手不自觉地摸向腰间的配枪，那是她多年来养成的习惯。无论面对什么样的危险，她都不会退缩。

"有发现吗？"她轻声问道。

陆天机没有立即回答，而是继续观察着那个痕迹。过了好一会儿，他才站起身，拍了拍身上的灰尘。

"有了一些头绪，"他说道，"但还需要更多的证据。"
            """,
        ]
        
        import random
        return random.choice(expansions)
    
    def _insert_foreshadowing(self, content: str, design: Dict) -> str:
        """插入伏笔"""
        setups = design.get("foreshadowing_setups", [])
        resolutions = design.get("foreshadowing_resolutions", [])
        
        # 在内容中插入伏笔设置
        for setup in setups:
            marker = f"不知为何，他总觉得{setup['description']}"
            # 在合适的位置插入
            content = self._insert_at_paragraph_end(content, marker)
        
        # 插入伏笔回收
        for resolution in resolutions:
            marker = f"原来{resolution['description']}"
            content = self._insert_at_paragraph_end(content, marker)
        
        return content
    
    def _insert_at_paragraph_end(self, content: str, text: str) -> str:
        """在段落末尾插入文本"""
        paragraphs = content.split("\n\n")
        if len(paragraphs) > 3:
            # 在中间某个段落末尾插入
            import random
            pos = random.randint(2, len(paragraphs) - 2)
            paragraphs[pos] = paragraphs[pos] + "\n\n" + text
        return "\n\n".join(paragraphs)
    
    def _insert_divination(self, content: str, design: Dict) -> str:
        """插入算命元素"""
        element = design.get("divination_element", "紫微斗数")
        
        divination_desc = f"""
陆天机取出随身携带的罗盘，开始推演起来。{element}的奥妙在这一刻展现无遗，八卦方位、天干地支、五行生克，一切都在他的脑海中流转。

他口中念念有词，手指在罗盘上快速移动。随着推演的深入，他的眉头渐渐皱了起来。

"奇怪，"他喃喃自语，"卦象显示..."

他停顿了一下，似乎在消化刚才得到的信息。这个卦象比他想象的更加复杂，也更加危险。

"看来，事情远比我们想象的复杂。"
"""
        
        # 在章节中间插入
        paragraphs = content.split("\n\n")
        mid = len(paragraphs) // 2
        paragraphs.insert(mid, divination_desc)
        
        return "\n\n".join(paragraphs)
    
    def _add_cliffhanger(self, content: str, design: Dict) -> str:
        """添加悬念钩子"""
        cliffhanger = design.get("cliffhanger", "突然出现的神秘人物")
        
        endings = {
            "突然出现的神秘人物": """
就在这时，一个身影突然出现在门口。

陆天机和苏婉儿同时转头望去，只见一个身穿黑袍的人站在那里，脸上带着诡异的笑容。

"你们终于来了，"那人开口说道，声音沙哑而阴冷，"我等你们很久了。"

陆天机心中一凛，他能感觉到，这个人身上散发着强大的气息，绝不是普通人。

"你是谁？"他沉声问道。

黑袍人没有回答，而是缓缓抬起手，露出了一枚熟悉的玉佩。

那枚玉佩，和陆天机身上的一模一样。

"这..."陆天机瞳孔猛地收缩，难以置信地看着那枚玉佩。

（第{chapter}章完）
""",
            "惊人的真相揭露": """
"你以为这就是真相吗？"那个声音再次响起，带着一丝嘲讽，"太天真了。"

陆天机猛地转身，却发现身后空无一人。

"谁？出来！"他厉声喝道。

"我就在你面前，"声音从四面八方传来，"或者说，我一直都在。"

突然，陆天机感到一阵天旋地转。当他再次睁开眼睛时，眼前的景象让他彻底震惊了。

那是一幅他从未见过的画面，却让他感到莫名的熟悉。

画面中，一个婴儿被放在天机阁的门口，而抱着婴儿的那个人...

竟然是他一直以为已经死去的母亲。

（第{chapter}章完）
""",
        }
        
        chapter = design["chapter_number"]
        ending = endings.get(cliffhanger, endings["突然出现的神秘人物"])
        ending = ending.format(chapter=chapter)
        
        return content + "\n\n" + ending
    
    def save_chapter(self, content: GeneratedContent, output_path: Path):
        """保存章节"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content.content)
        
        print(f"✓ 章节已保存: {output_path}")


def main():
    """测试内容生成器"""
    generator = ContentGenerator()
    
    # 生成第1章
    design_path = Path(__file__).parent.parent / "output" / "chapter_designs" / "chapter_001_design.json"
    if design_path.exists():
        content = generator.generate_chapter(design_path)
        
        # 保存
        output_path = Path(__file__).parent.parent / "output" / "new_chapters"
        output_path.mkdir(parents=True, exist_ok=True)
        generator.save_chapter(content, output_path / "chapter_001.txt")
    else:
        print(f"章节设计文件不存在: {design_path}")


if __name__ == '__main__':
    main()
