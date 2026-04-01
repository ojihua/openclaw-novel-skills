#!/usr/bin/env python3
"""
批量章节设计生成器
为第11-300章生成章节设计
"""

import json
from pathlib import Path
from typing import List, Dict
import random

class BatchChapterDesigner:
    """批量章节设计器"""
    
    def __init__(self):
        self.output_dir = Path(__file__).parent.parent / "output" / "chapter_designs"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载故事大纲
        self.story_outline = self._load_story_outline()
        
        # 场景地点库
        self.locations = [
            "昆仑山脚", "昆仑山腰", "昆仑山顶", "天机阁旧址", "逆天阁密室",
            "青石镇", "省城", "西部高原", "雪山", "冰川", "古道", "驿站",
            "客栈", "山洞", "密林", "峡谷", "悬崖", "瀑布", "湖泊", "草原",
            "沙漠", "戈壁", "古城", "废墟", "神殿", "祭坛", "禁地", "秘境",
            "警局", "医院", "茶馆", "酒楼", "街道", "码头", "车站", "机场",
            "陆天机住处", "苏婉儿住处", "张半仙住处", "莫问天密室"
        ]
        
        # 时间库
        self.times = ["清晨", "上午", "中午", "下午", "傍晚", "夜晚", "深夜", "黎明", "黄昏", "午夜"]
        
        # 情感基调库
        self.emotions = ["紧张", "悬疑", "恐惧", "震惊", "温情", "悲伤", "愤怒", "决心", "希望", "绝望"]
        
        # 算命元素库
        self.divination = [
            "紫微斗数", "八字命理", "奇门遁甲", "六爻占卜", "梅花易数",
            "面相手相", "风水堪舆", "称骨算命", "太乙神数", "铁板神数",
            "河洛理数", "六壬神课", "天机眼", "逆天诀", "偷天诀"
        ]
        
    def _load_story_outline(self) -> Dict:
        """加载故事大纲"""
        outline_path = Path(__file__).parent.parent / "output" / "story_outline.json"
        if outline_path.exists():
            with open(outline_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def get_arc_info(self, chapter_number: int) -> Dict:
        """获取章节所属篇章信息"""
        arcs = [
            {"name": "觉醒篇", "start": 1, "end": 20, "theme": "觉醒与启程"},
            {"name": "身世篇", "start": 21, "end": 50, "theme": "真相与抉择"},
            {"name": "对决篇", "start": 51, "end": 80, "theme": "正邪之战"},
            {"name": "昆仑篇", "start": 81, "end": 120, "theme": "寻根之旅"},
            {"name": "逆天篇", "start": 121, "end": 160, "theme": "逆天改命"},
            {"name": "决战篇", "start": 161, "end": 200, "theme": "终极对决"},
            {"name": "重生篇", "start": 201, "end": 250, "theme": "新生与重建"},
            {"name": "传承篇", "start": 251, "end": 300, "theme": "传承与永恒"}
        ]
        
        for arc in arcs:
            if arc["start"] <= chapter_number <= arc["end"]:
                return arc
        return arcs[-1]
    
    def generate_chapter_title(self, chapter_number: int, arc_name: str) -> str:
        """生成章节标题"""
        # 篇章特定标题库
        titles_by_arc = {
            "觉醒篇": ["天机眼", "命理", "异象", "初遇", "合作", "追查", "线索", "危机", "突破", "启程"],
            "身世篇": ["往事", "真相", "秘密", "身世", "父母", "莫问天", "逆天阁", "抉择", "决心", "复仇"],
            "对决篇": ["交锋", "战斗", "危机", "救援", "反击", "布局", "陷阱", "突围", "重伤", "觉醒"],
            "昆仑篇": ["昆仑", "雪山", "遗迹", "传承", "秘境", "封印", "母亲", "相见", "突破", "领悟"],
            "逆天篇": ["逆天", "大阵", "天下", "混乱", "抉择", "禁术", "联合", "准备", "决战", "前夕"],
            "决战篇": ["决战", "昆仑之巅", "母子", "相认", "莫问天", "崩溃", "封印", "破碎", "胜利", "代价"],
            "重生篇": ["重建", "清理", "余孽", "感情", "发展", "新秩序", "救赎", "莫问天", "原谅", "新生"],
            "传承篇": ["继任", "阁主", "收徒", "传艺", "成婚", "使命", "预言", "圆满", "结局", "永恒"]
        }
        
        arc_titles = titles_by_arc.get(arc_name, ["天机", "命理", "悬疑", "真相", "决战"])
        
        # 根据章节号选择标题
        if chapter_number <= 10:
            return random.choice(["天机阁传人", "离奇命案", "紫微斗数", "命格之谜", "奇门遁甲",
                                "六爻占卜", "梅花易数", "风水堪舆", "称骨算命", "逆天阁现"])
        
        title = random.choice(arc_titles)
        
        # 添加修饰词
        modifiers = ["之", "迷", "局", "战", "缘", "劫", "变", "秘", "录", "诀"]
        if random.random() > 0.5:
            title += random.choice(modifiers)
        
        return title
    
    def generate_scenes(self, chapter_number: int, arc_name: str) -> List[Dict]:
        """生成场景设计"""
        # 场景数量：3-5个
        num_scenes = random.randint(3, 5)
        
        scenes = []
        used_locations = set()
        
        for i in range(num_scenes):
            # 选择地点（避免重复）
            available_locations = [l for l in self.locations if l not in used_locations]
            if not available_locations:
                available_locations = self.locations
            
            location = random.choice(available_locations)
            used_locations.add(location)
            
            scene = {
                "scene_number": i + 1,
                "location": location,
                "time": random.choice(self.times),
                "characters": self._get_characters(chapter_number, arc_name),
                "summary": f"第{i+1}个场景的核心情节",
                "emotional_tone": random.choice(self.emotions),
                "word_count_target": random.randint(3000, 4000)
            }
            scenes.append(scene)
        
        return scenes
    
    def _get_characters(self, chapter_number: int, arc_name: str) -> List[str]:
        """获取出场人物"""
        base_chars = ["陆天机", "苏婉儿"]
        
        if chapter_number <= 50:
            base_chars.extend(["张半仙", "莫问天"])
        elif chapter_number <= 120:
            base_chars.extend(["张半仙", "莫问天", "莫倾城"])
        else:
            base_chars.extend(["张半仙", "莫问天", "莫倾城", "逆天阁杀手"])
        
        # 随机选择2-4个人物
        num_chars = random.randint(2, min(4, len(base_chars)))
        return random.sample(base_chars, num_chars)
    
    def generate_foreshadowing(self, chapter_number: int) -> List[str]:
        """生成伏笔设置"""
        foreshadowings = [
            "玉佩上的符文似乎隐藏着更深的秘密",
            "苏婉儿的配枪对邪术有特殊的克制作用",
            "莫问天的眼神中闪过一丝复杂的情绪",
            "张半仙欲言又止，似乎知道更多秘密",
            "陆天机感觉有人在暗中跟踪",
            "天机眼看到了一个模糊的未来画面",
            "某个路人的眼神让陆天机感到不安",
            "天空中的云彩形成了奇怪的图案",
            "一只乌鸦一直在跟着他们",
            "玉佩在特定时刻会发出微弱的光芒"
        ]
        
        # 选择2-4个伏笔
        num = random.randint(2, 4)
        return random.sample(foreshadowings, num)
    
    def generate_chapter_design(self, chapter_number: int) -> Dict:
        """生成单个章节设计"""
        arc_info = self.get_arc_info(chapter_number)
        title = self.generate_chapter_title(chapter_number, arc_info["name"])
        scenes = self.generate_scenes(chapter_number, arc_info["name"])
        
        design = {
            "chapter_number": chapter_number,
            "title": title,
            "summary": f"第{chapter_number}章，属于{arc_info['name']}，主题是{arc_info['theme']}",
            "word_count_target": 18000,
            "emotional_arc": "->".join(random.sample(self.emotions, min(4, len(self.emotions)))),
            "character_focus": self._get_characters(chapter_number, arc_info["name"]),
            "divination_element": random.choice(self.divination),
            "scenes": scenes,
            "foreshadowing_setups": self.generate_foreshadowing(chapter_number),
            "plot_points": [
                f"情节发展{chapter_number}-1",
                f"情节发展{chapter_number}-2",
                f"情节发展{chapter_number}-3"
            ],
            "ending_type": "阶段性收束",
            "ending_description": f"第{chapter_number}章自然收束，为第{chapter_number+1}章铺垫",
            "connection_to_next": f"铺垫第{chapter_number+1}章的情节发展"
        }
        
        return design
    
    def generate_batch(self, start_chapter: int, end_chapter: int) -> int:
        """批量生成章节设计"""
        generated = 0
        
        for chapter_num in range(start_chapter, end_chapter + 1):
            # 检查是否已存在
            design_path = self.output_dir / f"chapter_{chapter_num:03d}_design.json"
            if design_path.exists():
                continue
            
            # 生成设计
            design = self.generate_chapter_design(chapter_num)
            
            # 保存
            with open(design_path, 'w', encoding='utf-8') as f:
                json.dump(design, f, ensure_ascii=False, indent=2)
            
            generated += 1
            
            # 每10章报告一次
            if chapter_num % 10 == 0:
                print(f"已生成章节设计: {chapter_num}章")
        
        return generated


if __name__ == "__main__":
    designer = BatchChapterDesigner()
    
    # 生成第11-300章的设计
    print("开始生成第11-300章的章节设计...")
    count = designer.generate_batch(11, 300)
    print(f"\n完成！共生成 {count} 个章节设计文件")
