#!/usr/bin/env python3
"""
七猫小说写作Agent
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from base_agent import BaseNovelAgent, NovelConfig, Chapter
from typing import Dict, List


class QimaoNovelAgent(BaseNovelAgent):
    """七猫小说写作Agent"""
    
    def __init__(self, output_dir: str = None):
        if output_dir is None:
            output_dir = "/app/working/workspaces/default/active_skills/Novel-Writer-System/output/qimao"
        super().__init__("七猫小说写作Agent", output_dir)
        
        # 七猫风格特点
        self.style_features = {
            "chapter_length": 2500,  # 每章2500字左右
            "hook_frequency": 3,
            "cliffhanger_required": True,
            "dialogue_ratio": 0.35,
            "pacing": "fast",
            "satisfaction_points": 4,
            "female_oriented": True,  # 女性向为主
        }
    
    def create_novel(self, title: str, genre: str,
                     main_characters: List[Dict],
                     plot_outline: List[str]) -> Dict:
        """创建七猫风格小说"""
        config = NovelConfig(
            title=title,
            genre=genre,
            target_word_count=60000,  # 6万字起步
            chapter_count=24,
            words_per_chapter=2500,
            main_characters=main_characters,
            plot_outline=plot_outline,
            style="爽文、打脸、逆袭",
            tone="励志、爽快",
            keywords=self._get_genre_keywords(genre)
        )
        
        return super().create_novel(config)
    
    def _get_genre_keywords(self, genre: str) -> List[str]:
        """获取类型关键词"""
        keywords_map = {
            "总裁": ["总裁", "豪门", "契约", "闪婚", "隐婚", "离婚", "复婚"],
            "穿越": ["穿越", "古代", "王妃", "皇后", "宫斗", "宅斗", "权谋"],
            "重生": ["重生", "复仇", "打脸", "逆袭", "前世", "今生"],
            "神医": ["神医", "医术", "毒医", "炼丹", "治病", "救人"],
            "马甲": ["马甲", "掉马", "多重身份", "隐藏", "震惊"],
        }
        return keywords_map.get(genre, ["爽", "打脸", "逆袭", "震惊"])
    
    def generate_chapter(self, chapter_number: int,
                         previous_content: str = "") -> Chapter:
        """生成七猫风格章节"""
        outline = self.novel_config.plot_outline[chapter_number - 1] \
                  if chapter_number <= len(self.novel_config.plot_outline) else ""
        
        content = self._generate_sample_content(chapter_number, outline)
        
        chapter = Chapter(
            number=chapter_number,
            title=f"第{chapter_number}章",
            content=content,
            word_count=len(content),
            summary=self._generate_summary(content),
            hooks=self._extract_hooks(content),
            cliffhanger=self._generate_cliffhanger(content, chapter_number)
        )
        
        return chapter
    
    def _generate_sample_content(self, chapter_number: int, outline: str) -> str:
        """生成示例内容"""
        content = f"""（这是第{chapter_number}章的七猫风格示例）

"离婚协议书，签了吧。"

男人冷漠的声音在客厅里回荡。

苏婉看着眼前这个结婚三年的男人，心中一片冰凉。

三年前，她为了家族利益，嫁给了这个不爱她的男人。

三年来，她尽心尽力做一个好妻子。

换来的，却是一份离婚协议书。

"好，我签。"

苏婉拿起笔，毫不犹豫地签下了自己的名字。

男人愣了一下，似乎没想到她会这么爽快。

"你..."

"傅先生，从此以后，我们两不相欠。"

苏婉站起身，挺直了脊背。

她不再是那个唯唯诺诺的傅太太了。

走出傅家大门的那一刻，苏婉深吸一口气。

三年了，她终于自由了。

但就在这时，一辆豪车停在了她面前。

车窗降下，露出一张俊美绝伦的脸。

"苏小姐，有兴趣谈谈合作吗？"

苏婉认出了这个人。

帝都第一豪门，陆氏集团的掌权人——陆霆。

"陆总？"

"我知道你的能力，也知道你这些年在傅家受的委屈。"

陆霆嘴角勾起一抹意味深长的笑容。

"跟我合作，我帮你打脸傅家，如何？"

苏婉愣住了。

（本章情节根据大纲展开：{outline}）

【打脸环节】
苏婉展现实力，震惊众人...

【章末悬念】
就在这时，傅家的电话打了过来。

"苏婉，你最好立刻回来，否则..."

电话那头传来傅母威胁的声音。

苏婉冷笑一声。

"否则怎样？"

"否则，我就让你那个病重的母亲..."

苏婉的脸色瞬间变了。

（本章完）
"""
        return content
    
    def _generate_summary(self, content: str) -> str:
        """生成章节摘要"""
        return content[:90] + "..." if len(content) > 90 else content
    
    def _extract_hooks(self, content: str) -> List[str]:
        """提取钩子"""
        hooks = []
        lines = content.split('\n')
        for line in lines:
            if any(marker in line for marker in ['震惊', '竟然', '没想到', '愣住']):
                hooks.append(line.strip())
        return hooks[:3]
    
    def _generate_cliffhanger(self, content: str, chapter_number: int) -> str:
        """生成悬念"""
        return f"危机降临，女主将如何应对？"
    
    def get_platform_requirements(self) -> Dict:
        """获取七猫小说要求"""
        return {
            "platform": "七猫小说",
            "min_chapter_words": 2000,
            "recommended_chapter_words": 2500,
            "update_frequency": "每天2-4章",
            "contract_requirement": "3万字可申请签约",
            "recommendation": "稳定更新，爽文为主",
            "style": "爽文、打脸、逆袭",
            "avoid": "虐主、过于文艺",
        }


if __name__ == '__main__':
    agent = QimaoNovelAgent()
    result = agent.create_novel(
        title="离婚后，我成了豪门千金",
        genre="总裁",
        main_characters=[
            {"name": "苏婉", "description": "女主，离婚后逆袭"},
            {"name": "陆霆", "description": "男主，豪门总裁"}
        ],
        plot_outline=[
            "第一章：离婚",
            "第二章：合作",
            "第三章：打脸",
        ]
    )
    print(result)
