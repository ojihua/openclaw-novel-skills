#!/usr/bin/env python3
"""
第二层：章节设计师 (Chapter Designer)
为每章设计详细情节、场景、人物、冲突和悬念
"""

import json
import random
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class Scene:
    """场景设计"""
    scene_number: int
    location: str
    time: str
    characters: List[str]
    summary: str
    key_dialogues: List[str]
    emotional_tone: str
    word_count_target: int  # 目标字数


@dataclass
class Conflict:
    """冲突设计"""
    conflict_type: str  # 人物冲突、内心冲突、环境冲突
    setup: str
    escalation: str
    climax: str
    resolution: str
    intensity: int  # 1-10


@dataclass
class Suspense:
    """悬念设计"""
    suspense_type: str  # 信息差、时间压力、未知威胁等
    setup: str
    maintenance: str
    resolution: str


@dataclass
class ChapterDesign:
    """章节设计"""
    chapter_number: int
    title: str
    summary: str
    scenes: List[Scene]
    conflicts: List[Conflict]
    suspenses: List[Suspense]
    foreshadowing_setups: List[Dict]
    foreshadowing_resolutions: List[Dict]
    character_focus: List[str]
    divination_element: str
    emotional_arc: str
    cliffhanger: str
    word_count_target: int


class ChapterDesigner:
    """章节设计师"""
    
    def __init__(self, outline_path: Path = None):
        self.outline_path = outline_path or Path(__file__).parent.parent / "output" / "story_outline.json"
        self.outline = self._load_outline()
        
    def _load_outline(self) -> Dict:
        """加载故事大纲"""
        if self.outline_path.exists():
            with open(self.outline_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def design_chapter(self, chapter_number: int) -> ChapterDesign:
        """
        设计单个章节
        
        Args:
            chapter_number: 章节号
            
        Returns:
            章节设计对象
        """
        print(f"正在设计第{chapter_number}章...")
        
        # 获取所属故事弧线
        arc = self._get_arc_for_chapter(chapter_number)
        
        # 获取伏笔信息
        foreshadowings = self._get_foreshadowings_for_chapter(chapter_number)
        
        # 生成标题
        title = self._generate_title(chapter_number, arc)
        
        # 设计场景
        scenes = self._design_scenes(chapter_number, arc)
        
        # 设计冲突
        conflicts = self._design_conflicts(chapter_number)
        
        # 设计悬念
        suspenses = self._design_suspenses(chapter_number)
        
        # 选择算命元素
        divination_element = self._select_divination_element(chapter_number)
        
        # 设计情感弧线
        emotional_arc = self._design_emotional_arc(chapter_number)
        
        # 设计悬念钩子
        cliffhanger = self._design_cliffhanger(chapter_number)
        
        design = ChapterDesign(
            chapter_number=chapter_number,
            title=title,
            summary=self._generate_summary(chapter_number, scenes),
            scenes=scenes,
            conflicts=conflicts,
            suspenses=suspenses,
            foreshadowing_setups=foreshadowings["setups"],
            foreshadowing_resolutions=foreshadowings["resolutions"],
            character_focus=self._select_characters(chapter_number),
            divination_element=divination_element,
            emotional_arc=emotional_arc,
            cliffhanger=cliffhanger,
            word_count_target=15000  # 目标15000字节
        )
        
        print(f"✓ 第{chapter_number}章设计完成")
        print(f"  - 标题: {title}")
        print(f"  - 场景: {len(scenes)} 个")
        print(f"  - 冲突: {len(conflicts)} 个")
        print(f"  - 悬念: {len(suspenses)} 个")
        print(f"  - 伏笔设置: {len(foreshadowings['setups'])} 个")
        print(f"  - 伏笔回收: {len(foreshadowings['resolutions'])} 个")
        
        return design
    
    def _get_arc_for_chapter(self, chapter_number: int) -> Dict:
        """获取章节所属故事弧线"""
        if not self.outline:
            return {}
        
        for arc in self.outline.get("arcs", []):
            if arc["start_chapter"] <= chapter_number <= arc["end_chapter"]:
                return arc
        return {}
    
    def _get_foreshadowings_for_chapter(self, chapter_number: int) -> Dict:
        """获取章节的伏笔信息"""
        setups = []
        resolutions = []
        
        if self.outline:
            for fs in self.outline.get("foreshadowings", []):
                if fs["setup_chapter"] == chapter_number:
                    setups.append({
                        "id": fs["id"],
                        "description": fs["setup_description"],
                        "importance": fs["importance"]
                    })
                if fs["resolution_chapter"] == chapter_number:
                    resolutions.append({
                        "id": fs["id"],
                        "description": fs["resolution_description"],
                        "importance": fs["importance"]
                    })
        
        return {"setups": setups, "resolutions": resolutions}
    
    def _generate_title(self, chapter_number: int, arc: Dict) -> str:
        """生成章节标题"""
        # 根据故事弧线选择标题风格
        arc_name = arc.get("name", "")
        
        title_templates = {
            "觉醒篇": [
                "天机阁传人", "离奇命案", "紫微斗数", "命格之谜",
                "奇门遁甲", "阴阳眼", "前世今生", "风水煞气"
            ],
            "身世篇": [
                "身世之谜", "父母往事", "逆天阁现", "真相初现",
                "莫问天", "莫倾城", "天机玉佩", "血脉觉醒"
            ],
            "对决篇": [
                "正邪交锋", "天机阁劫", "生死一战", "逆天改命",
                "师徒情深", "最终对决", "感化", "镇压"
            ],
            "重建篇": [
                "重建天机阁", "新徒入门", "日常妖魔", "昆仑异象",
                "血魔现身", "玄清求助", "封印松动", "前往昆仑"
            ],
            "昆仑篇": [
                "昆仑山", "上古封印", "血魔伏诛", "补天石",
                "玄清牺牲", "饕餮封印", "蓬莱仙岛", "九头蛇"
            ],
            "蓬莱篇": [
                "蓬莱仙岛", "九头蛇", "补天石", "蓬莱子",
                "阴谋初现", "真相揭露", "对峙", "永生之秘"
            ],
            "真相篇": [
                "蓬莱往事", "永生之谜", "危机", "突破",
                "联手", "伏诛", "新的威胁", "集结"
            ],
            "终局篇": [
                "最终大战", "牺牲", "救赎", "重建",
                "新的开始", "传承", "守护", "天机秘录"
            ]
        }
        
        if arc_name in title_templates:
            titles = title_templates[arc_name]
            # 根据章节号在弧线中的位置选择标题
            arc_start = arc.get("start_chapter", 1)
            position = chapter_number - arc_start
            if position < len(titles):
                return titles[position]
        
        return f"第{chapter_number}章"
    
    def _design_scenes(self, chapter_number: int, arc: Dict) -> List[Scene]:
        """设计场景"""
        scenes = []
        
        # 根据章节位置决定场景数量
        arc_name = arc.get("name", "")
        
        if arc_name in ["对决篇", "昆仑篇", "终局篇"]:
            num_scenes = random.randint(4, 6)  # 高潮章节场景较多
        elif arc_name in ["觉醒篇", "重建篇"]:
            num_scenes = random.randint(3, 5)  # 日常章节场景适中
        else:
            num_scenes = random.randint(3, 4)  # 其他章节
        
        # 场景地点选项
        locations = [
            "天机阁", "案发现场", "警局", "莫问天密室", "昆仑山",
            "蓬莱仙岛", "街道", "茶楼", "古墓", "密室", "山洞"
        ]
        
        # 时间选项
        times = ["清晨", "上午", "中午", "下午", "傍晚", "夜晚", "深夜", "黎明"]
        
        # 情感基调
        tones = ["紧张", "悬疑", "悲伤", "愤怒", "希望", "决绝", "温情", "恐惧"]
        
        for i in range(num_scenes):
            scene = Scene(
                scene_number=i + 1,
                location=random.choice(locations),
                time=random.choice(times),
                characters=self._select_characters(chapter_number),
                summary=f"第{i+1}个场景的核心情节",
                key_dialogues=[],
                emotional_tone=random.choice(tones),
                word_count_target=3000  # 每个场景约3000字节
            )
            scenes.append(scene)
        
        return scenes
    
    def _design_conflicts(self, chapter_number: int) -> List[Conflict]:
        """设计冲突"""
        conflicts = []
        
        # 主要冲突类型
        conflict_types = [
            ("人物冲突", "言语交锋", "矛盾升级", "正面对抗", "一方退让"),
            ("内心冲突", "两难抉择", "天人交战", "下定决心", "做出选择"),
            ("环境冲突", "突发危机", "险象环生", "生死一线", "绝处逢生"),
        ]
        
        # 每章1-2个冲突
        num_conflicts = random.randint(1, 2)
        
        for i in range(num_conflicts):
            conflict_type, setup, escalation, climax, resolution = random.choice(conflict_types)
            
            conflict = Conflict(
                conflict_type=conflict_type,
                setup=setup,
                escalation=escalation,
                climax=climax,
                resolution=resolution,
                intensity=random.randint(6, 10)
            )
            conflicts.append(conflict)
        
        return conflicts
    
    def _design_suspenses(self, chapter_number: int) -> List[Suspense]:
        """设计悬念"""
        suspenses = []
        
        # 悬念类型
        suspense_types = [
            ("信息差", "角色知道但读者不知道的秘密"),
            ("时间压力", "倒计时，期限将至"),
            ("未知威胁", "看不见的敌人或危险"),
            ("身份谜团", "神秘人物的真实身份"),
            ("预言暗示", "不祥的预言或预感"),
            ("物品谜团", "神秘物品的作用"),
        ]
        
        # 每章1-2个悬念
        num_suspenses = random.randint(1, 2)
        
        for i in range(num_suspenses):
            suspense_type, description = random.choice(suspense_types)
            
            suspense = Suspense(
                suspense_type=suspense_type,
                setup=f"设置{suspense_type}",
                maintenance=f"维持{suspense_type}的紧张感",
                resolution=f"揭晓{suspense_type}的真相"
            )
            suspenses.append(suspense)
        
        return suspenses
    
    def _select_divination_element(self, chapter_number: int) -> str:
        """选择算命元素"""
        elements = [
            "紫微斗数", "八字命理", "奇门遁甲", "六爻占卜",
            "梅花易数", "面相手相", "风水堪舆", "称骨算命"
        ]
        
        # 根据章节号循环选择
        return elements[(chapter_number - 1) % len(elements)]
    
    def _select_characters(self, chapter_number: int) -> List[str]:
        """选择本章出场人物"""
        all_characters = [
            "陆天机", "苏婉儿", "张半仙", "莫问天",
            "玄清", "蓬莱子", "鬼道人", "血魔"
        ]
        
        # 必出人物
        must_appear = ["陆天机"]
        
        # 根据章节选择其他人物
        if chapter_number <= 20:
            optional = ["苏婉儿", "张半仙"]
        elif chapter_number <= 50:
            optional = ["苏婉儿", "张半仙", "莫问天"]
        elif chapter_number <= 80:
            optional = ["苏婉儿", "莫问天", "鬼道人"]
        elif chapter_number <= 110:
            optional = ["苏婉儿", "玄清", "血魔"]
        elif chapter_number <= 140:
            optional = ["苏婉儿", "玄清", "蓬莱子"]
        else:
            optional = ["苏婉儿", "蓬莱子"]
        
        # 随机选择2-3个可选人物
        num_optional = random.randint(2, min(3, len(optional)))
        selected = random.sample(optional, num_optional)
        
        return must_appear + selected
    
    def _design_emotional_arc(self, chapter_number: int) -> str:
        """设计情感弧线"""
        arcs = [
            "平静->紧张->高潮->缓和",
            "疑惑->调查->发现->震惊",
            "冲突->对抗->危机->化解",
            "悲伤->回忆->感悟->振作",
            "紧张->升级->爆发->平息",
        ]
        return random.choice(arcs)
    
    def _design_cliffhanger(self, chapter_number: int) -> str:
        """设计悬念钩子"""
        cliffhangers = [
            "突然出现的神秘人物",
            "惊人的真相揭露",
            "生死攸关的危机",
            "意外的转折",
            "未完成的对话",
            "突如其来的攻击",
            "神秘的预言",
            "意外的发现",
        ]
        return random.choice(cliffhangers)
    
    def _generate_summary(self, chapter_number: int, scenes: List[Scene]) -> str:
        """生成章节摘要"""
        summary = f"第{chapter_number}章"
        if scenes:
            summary += f"包含{len(scenes)}个场景："
            summary += "、".join([f"在{s.location}的{s.emotional_tone}情节" for s in scenes[:3]])
        return summary
    
    def save_design(self, design: ChapterDesign, output_path: Path):
        """保存章节设计"""
        data = {
            "chapter_number": design.chapter_number,
            "title": design.title,
            "summary": design.summary,
            "word_count_target": design.word_count_target,
            "scenes": [
                {
                    "scene_number": s.scene_number,
                    "location": s.location,
                    "time": s.time,
                    "characters": s.characters,
                    "summary": s.summary,
                    "emotional_tone": s.emotional_tone,
                    "word_count_target": s.word_count_target
                }
                for s in design.scenes
            ],
            "conflicts": [
                {
                    "conflict_type": c.conflict_type,
                    "setup": c.setup,
                    "escalation": c.escalation,
                    "climax": c.climax,
                    "resolution": c.resolution,
                    "intensity": c.intensity
                }
                for c in design.conflicts
            ],
            "suspenses": [
                {
                    "suspense_type": s.suspense_type,
                    "setup": s.setup,
                    "maintenance": s.maintenance,
                    "resolution": s.resolution
                }
                for s in design.suspenses
            ],
            "foreshadowing_setups": design.foreshadowing_setups,
            "foreshadowing_resolutions": design.foreshadowing_resolutions,
            "character_focus": design.character_focus,
            "divination_element": design.divination_element,
            "emotional_arc": design.emotional_arc,
            "cliffhanger": design.cliffhanger
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 章节设计已保存: {output_path}")


def main():
    """测试章节设计师"""
    designer = ChapterDesigner()
    
    # 设计第1章
    design = designer.design_chapter(1)
    
    # 保存设计
    output_path = Path(__file__).parent.parent / "output" / "chapter_designs"
    output_path.mkdir(parents=True, exist_ok=True)
    designer.save_design(design, output_path / "chapter_001_design.json")
    
    # 设计第50章（身世篇高潮）
    design_50 = designer.design_chapter(50)
    designer.save_design(design_50, output_path / "chapter_050_design.json")


if __name__ == '__main__':
    main()
