#!/usr/bin/env python3
"""
第一层：大纲规划器 (Outline Planner)
负责整体故事大纲规划、伏笔设计、人物成长弧线
"""

import yaml
import json
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class StoryArc:
    """故事弧线"""
    name: str
    start_chapter: int
    end_chapter: int
    summary: str
    key_events: List[str]
    foreshadowing_points: List[Dict[str, Any]]
    character_development: Dict[str, str]


@dataclass
class Foreshadowing:
    """伏笔设计"""
    id: str
    setup_chapter: int
    setup_description: str
    resolution_chapter: int
    resolution_description: str
    importance: str  # major, minor


@dataclass
class StoryOutline:
    """故事大纲"""
    title: str
    genre: str
    total_chapters: int
    summary: str
    arcs: List[StoryArc]
    foreshadowings: List[Foreshadowing]
    themes: List[str]
    tone: str


class OutlinePlanner:
    """大纲规划器"""
    
    def __init__(self, config_path: Path = None):
        self.config_path = config_path or Path(__file__).parent.parent / "config"
        self.character_profiles = self._load_character_profiles()
        
    def _load_character_profiles(self) -> Dict:
        """加载人物档案"""
        profile_file = self.config_path / "character_profiles.yaml"
        if profile_file.exists():
            with open(profile_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}
    
    def create_outline(self, title: str, genre: str, total_chapters: int = 300) -> StoryOutline:
        """
        创建故事大纲
        
        Args:
            title: 作品标题
            genre: 题材类型
            total_chapters: 总章节数
            
        Returns:
            故事大纲对象
        """
        print(f"正在创建《{title}》故事大纲...")
        
        # 生成故事弧线
        arcs = self._generate_arcs(total_chapters)
        
        # 生成伏笔设计
        foreshadowings = self._generate_foreshadowings(total_chapters)
        
        # 生成整体摘要
        summary = self._generate_summary(title, arcs)
        
        outline = StoryOutline(
            title=title,
            genre=genre,
            total_chapters=total_chapters,
            summary=summary,
            arcs=arcs,
            foreshadowings=foreshadowings,
            themes=["命运与选择", "正邪之辨", "亲情与仇恨", "成长与责任"],
            tone="悬疑紧张，情感深沉，正邪对立激烈"
        )
        
        print(f"✓ 大纲创建完成")
        print(f"  - 故事弧线: {len(arcs)} 个")
        print(f"  - 伏笔设计: {len(foreshadowings)} 个")
        print(f"  - 总章节: {total_chapters} 章")
        
        return outline
    
    def _generate_arcs(self, total_chapters: int) -> List[StoryArc]:
        """生成故事弧线"""
        arcs = []
        
        # 《天机秘录》故事结构
        arc_definitions = [
            {
                "name": "觉醒篇",
                "chapters": (1, 20),
                "summary": "陆天机觉醒天机眼，开始调查离奇命案，逐渐接触算命世界",
                "events": [
                    "第1章：觉醒天机眼",
                    "第5章：首次使用紫微斗数破案",
                    "第10章：遇到苏婉儿",
                    "第15章：发现父母死亡线索",
                    "第20章：得知逆天阁存在"
                ]
            },
            {
                "name": "身世篇",
                "chapters": (21, 50),
                "summary": "调查身世之谜，发现莫问天是杀父母凶手，也是自己的舅舅",
                "events": [
                    "第25章：找到父母遗物",
                    "第30章：得知莫问天身份",
                    "第35章：与莫问天首次交锋",
                    "第40章：张半仙透露往事",
                    "第45章：得知莫倾城是自己母亲",
                    "第50章：身世真相大白"
                ]
            },
            {
                "name": "对决篇",
                "chapters": (51, 80),
                "summary": "与莫问天多次交锋，最终将其感化并镇压",
                "events": [
                    "第55章：天机阁被袭",
                    "第60章：苏婉儿身世线索",
                    "第65章：正邪大战爆发",
                    "第70章：陆天机重伤",
                    "第75章：领悟新的天机术",
                    "第80章：感化莫问天，将其镇压"
                ]
            },
            {
                "name": "重建篇",
                "chapters": (81, 110),
                "summary": "重建天机阁，处理日常妖魔事件，同时调查新的威胁",
                "events": [
                    "第85章：天机阁重建完成",
                    "第90章：收徒传艺",
                    "第95章：发现昆仑山异常",
                    "第100章：血魔出现",
                    "第105章：玄清求助",
                    "第110章：前往昆仑山"
                ]
            },
            {
                "name": "昆仑篇",
                "chapters": (111, 140),
                "summary": "昆仑山封印松动，血魔企图释放饕餮，最终伏诛",
                "events": [
                    "第115章：抵达昆仑山",
                    "第120章：了解封印历史",
                    "第125章：与血魔激战",
                    "第130章：封印被破坏",
                    "第135章：寻找补天石",
                    "第140章：玄清牺牲封印饕餮"
                ]
            },
            {
                "name": "蓬莱篇",
                "chapters": (141, 170),
                "summary": "前往蓬莱仙岛寻找补天石，发现蓬莱子的阴谋",
                "events": [
                    "第145章：前往蓬莱仙岛",
                    "第150章：遇到九头蛇",
                    "第155章：获得补天石",
                    "第160章：发现蓬莱子有问题",
                    "第165章：揭露蓬莱子阴谋",
                    "第170章：与蓬莱子对峙"
                ]
            },
            {
                "name": "真相篇",
                "chapters": (171, 200),
                "summary": "揭开蓬莱子的真实目的，发现更大的阴谋",
                "events": [
                    "第175章：蓬莱子的过去",
                    "第180章：永生之秘",
                    "第185章：陆天机陷入危机",
                    "第190章：苏婉儿突破",
                    "第195章：联手对抗蓬莱子",
                    "第200章：蓬莱子伏诛"
                ]
            },
            {
                "name": "终局篇",
                "chapters": (201, 300),
                "summary": "最终决战，守护天下苍生，陆天机成为一代宗师",
                "events": [
                    "第210章：新的威胁出现",
                    "第230章：集结正道力量",
                    "第250章：最终大战爆发",
                    "第270章：牺牲与救赎",
                    "第290章：重建秩序",
                    "第300章：新的开始"
                ]
            }
        ]
        
        for arc_def in arc_definitions:
            arc = StoryArc(
                name=arc_def["name"],
                start_chapter=arc_def["chapters"][0],
                end_chapter=arc_def["chapters"][1],
                summary=arc_def["summary"],
                key_events=arc_def["events"],
                foreshadowing_points=[],
                character_development={}
            )
            arcs.append(arc)
        
        return arcs
    
    def _generate_foreshadowings(self, total_chapters: int) -> List[Foreshadowing]:
        """生成伏笔设计"""
        foreshadowings = []
        
        # 主要伏笔
        major_foreshadowings = [
            {
                "id": "FS001",
                "setup": (3, "陆天机发现玉佩上的纹路似乎隐藏着什么"),
                "resolution": (45, "玉佩纹路是莫倾城留下的线索，指向莫问天"),
            },
            {
                "id": "FS002",
                "setup": (8, "苏婉儿提到父亲失踪前提到过'天机'二字"),
                "resolution": (85, "苏婉儿父亲曾是天机阁弟子，知道陆天机身世"),
            },
            {
                "id": "FS003",
                "setup": (15, "张半仙看着陆天机欲言又止"),
                "resolution": (40, "张半仙知道陆天机父母死亡真相，但不敢说"),
            },
            {
                "id": "FS004",
                "setup": (25, "莫问天看到陆天机的眼睛时愣了一下"),
                "resolution": (50, "莫问天发现陆天机眼睛像妹妹莫倾城"),
            },
            {
                "id": "FS005",
                "setup": (55, "天机阁地下传来奇怪的震动"),
                "resolution": (120, "地下封印着上古妖魔，与昆仑山封印相连"),
            },
            {
                "id": "FS006",
                "setup": (95, "玄清提到封印需要'特殊血脉'才能加固"),
                "resolution": (180, "陆天机身负天机阁和逆天阁双重血脉，是加固封印的关键"),
            },
            {
                "id": "FS007",
                "setup": (125, "蓬莱子给补天石时眼神闪烁"),
                "resolution": (160, "补天石被动了手脚，会削弱陆天机"),
            },
            {
                "id": "FS008",
                "setup": (145, "九头蛇说'你也被利用了'"),
                "resolution": (165, "蓬莱子利用陆天机收集妖兽精气"),
            },
        ]
        
        for fs_def in major_foreshadowings:
            fs = Foreshadowing(
                id=fs_def["id"],
                setup_chapter=fs_def["setup"][0],
                setup_description=fs_def["setup"][1],
                resolution_chapter=fs_def["resolution"][0],
                resolution_description=fs_def["resolution"][1],
                importance="major"
            )
            foreshadowings.append(fs)
        
        # 次要伏笔（每章1-2个）
        for i in range(1, total_chapters + 1):
            if i % 10 == 0:  # 每10章一个次要伏笔
                fs = Foreshadowing(
                    id=f"FS{i:03d}",
                    setup_chapter=i,
                    setup_description=f"第{i}章设置的次要伏笔",
                    resolution_chapter=min(i + 20, total_chapters),
                    resolution_description=f"第{min(i + 20, total_chapters)}章回收",
                    importance="minor"
                )
                foreshadowings.append(fs)
        
        return foreshadowings
    
    def _generate_summary(self, title: str, arcs: List[StoryArc]) -> str:
        """生成整体摘要"""
        summary = f"《{title}》讲述了天机阁传人陆天机觉醒天机眼后，"
        summary += "调查离奇命案，逐渐揭开身世之谜的故事。"
        summary += "他发现杀父母的仇人竟是自己的舅舅莫问天，"
        summary += "在正邪对决中，他不仅要面对强大的敌人，"
        summary += "还要面对命运的选择。最终，他化解了正邪之争，"
        summary += "守护了天下苍生，成为一代宗师。"
        return summary
    
    def get_chapter_foreshadowings(self, chapter_num: int, outline: StoryOutline) -> Dict:
        """
        获取指定章节的伏笔信息
        
        Args:
            chapter_num: 章节号
            outline: 故事大纲
            
        Returns:
            该章节的伏笔设置和回收信息
        """
        setups = []
        resolutions = []
        
        for fs in outline.foreshadowings:
            if fs.setup_chapter == chapter_num:
                setups.append({
                    "id": fs.id,
                    "description": fs.setup_description,
                    "importance": fs.importance
                })
            if fs.resolution_chapter == chapter_num:
                resolutions.append({
                    "id": fs.id,
                    "description": fs.resolution_description,
                    "importance": fs.importance
                })
        
        return {
            "setups": setups,
            "resolutions": resolutions
        }
    
    def get_arc_for_chapter(self, chapter_num: int, outline: StoryOutline) -> StoryArc:
        """获取章节所属的故事弧线"""
        for arc in outline.arcs:
            if arc.start_chapter <= chapter_num <= arc.end_chapter:
                return arc
        return None
    
    def save_outline(self, outline: StoryOutline, output_path: Path):
        """保存大纲到文件"""
        data = {
            "title": outline.title,
            "genre": outline.genre,
            "total_chapters": outline.total_chapters,
            "summary": outline.summary,
            "themes": outline.themes,
            "tone": outline.tone,
            "arcs": [
                {
                    "name": arc.name,
                    "start_chapter": arc.start_chapter,
                    "end_chapter": arc.end_chapter,
                    "summary": arc.summary,
                    "key_events": arc.key_events
                }
                for arc in outline.arcs
            ],
            "foreshadowings": [
                {
                    "id": fs.id,
                    "setup_chapter": fs.setup_chapter,
                    "setup_description": fs.setup_description,
                    "resolution_chapter": fs.resolution_chapter,
                    "resolution_description": fs.resolution_description,
                    "importance": fs.importance
                }
                for fs in outline.foreshadowings
            ]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 大纲已保存: {output_path}")


def main():
    """测试大纲规划器"""
    planner = OutlinePlanner()
    
    # 创建大纲
    outline = planner.create_outline(
        title="天机秘录",
        genre="算命悬疑",
        total_chapters=300
    )
    
    # 保存大纲
    output_path = Path(__file__).parent.parent / "output" / "story_outline.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    planner.save_outline(outline, output_path)
    
    # 测试获取章节伏笔
    chapter_fs = planner.get_chapter_foreshadowings(3, outline)
    print(f"\n第3章伏笔:")
    print(f"  设置: {len(chapter_fs['setups'])} 个")
    print(f"  回收: {len(chapter_fs['resolutions'])} 个")


if __name__ == '__main__':
    main()
