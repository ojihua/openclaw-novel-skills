#!/usr/bin/env python3
"""
番茄小说写作Agent
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from base_agent import BaseNovelAgent, NovelConfig, Chapter
from typing import Dict, List


class FanqieNovelAgent(BaseNovelAgent):
    """番茄小说写作Agent"""
    
    def __init__(self, output_dir: str = None):
        if output_dir is None:
            output_dir = "/app/working/workspaces/default/active_skills/Novel-Writer-System/output/fanqie"
        super().__init__("番茄小说写作Agent", output_dir)
        
        # 番茄风格特点
        self.style_features = {
            "chapter_length": 2000,  # 每章2000字左右
            "hook_frequency": 2,  # 每章2-3个钩子
            "cliffhanger_required": True,
            "dialogue_ratio": 0.4,  # 对话占比40%
            "pacing": "medium",  # 中等节奏
            "satisfaction_points": 3,  # 每章3-4个爽点
            "emotional": True,  # 注重情感
        }
    
    def create_novel(self, title: str, genre: str,
                     main_characters: List[Dict],
                     plot_outline: List[str]) -> Dict:
        """创建番茄风格小说"""
        config = NovelConfig(
            title=title,
            genre=genre,
            target_word_count=50000,  # 5万字起步
            chapter_count=25,
            words_per_chapter=2000,
            main_characters=main_characters,
            plot_outline=plot_outline,
            style="轻松、甜宠、情感细腻",
            tone="温馨、治愈",
            keywords=self._get_genre_keywords(genre)
        )
        
        return super().create_novel(config)
    
    def _get_genre_keywords(self, genre: str) -> List[str]:
        """获取类型关键词"""
        keywords_map = {
            "甜宠": ["甜", "宠", "撩", "撩人", "心动", "甜蜜", "温柔"],
            "虐恋": ["虐", "泪", "心痛", "误会", "分离", "重逢", "原谅"],
            "重生": ["重生", "前世", "今生", "弥补", "珍惜", "改变"],
            "系统": ["系统", "任务", "奖励", "升级", "攻略", "好感度"],
            "娱乐圈": ["影帝", "影后", "热搜", "粉丝", "综艺", "剧本"],
        }
        return keywords_map.get(genre, ["甜", "宠", "撩", "心动"])
    
    def generate_chapter(self, chapter_number: int,
                         previous_content: str = "") -> Chapter:
        """生成番茄风格章节"""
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
        content = f"""（这是第{chapter_number}章的番茄风格示例）

清晨，阳光透过薄纱窗帘洒进房间。

苏婉睁开眼睛，发现自己正躺在一个陌生的房间里。

"这是哪里？"

她坐起身，环顾四周。

房间布置得很温馨，粉色的床单，白色的家具，还有...

一张照片。

苏婉拿起照片，瞳孔猛地收缩。

照片上的人，赫然是她自己。

但照片的背景，她却从未见过。

"你醒了？"

一个低沉的声音从门口传来。

苏婉转头，看到一个高大的身影逆光站在门口。

阳光从他身后洒进来，给他镀上了一层金色的光晕。

"你是谁？"

苏婉下意识抓紧了被子。

男人走进房间，俊美的脸上带着一丝玩味的笑容。

"怎么，连自己的未婚夫都不认识了？"

"未...未婚夫？"

苏婉愣住了。

她什么时候有了未婚夫？

（本章情节根据大纲展开：{outline}）

【情感互动】
两人之间的误会与甜蜜...

【章末悬念】
就在这时，苏婉的手机突然响了。

屏幕上显示着一个陌生的号码。

她犹豫了一下，还是接了起来。

"苏婉，你以为你能逃得掉吗？"

电话那头传来一个阴冷的声音。

苏婉的脸色瞬间变得苍白。

这个声音...

她死都不会忘记！

（本章完）
"""
        return content
    
    def _generate_summary(self, content: str) -> str:
        """生成章节摘要"""
        return content[:80] + "..." if len(content) > 80 else content
    
    def _extract_hooks(self, content: str) -> List[str]:
        """提取钩子"""
        hooks = []
        lines = content.split('\n')
        for line in lines:
            if any(marker in line for marker in ['竟然', '没想到', '突然', '震惊']):
                hooks.append(line.strip())
        return hooks[:2]
    
    def _generate_cliffhanger(self, content: str, chapter_number: int) -> str:
        """生成悬念"""
        return f"危机降临，苏婉将如何应对？"
    
    def get_platform_requirements(self) -> Dict:
        """获取番茄小说要求"""
        return {
            "platform": "番茄小说",
            "min_chapter_words": 1000,
            "recommended_chapter_words": 2000,
            "update_frequency": "每天2-4章",
            "contract_requirement": "2万字可申请签约",
            "recommendation": "稳定更新，注重情感",
            "style": "轻松、甜宠、情感细腻",
            "avoid": "过于虐心、政治敏感",
        }


if __name__ == '__main__':
    agent = FanqieNovelAgent()
    result = agent.create_novel(
        title="重生之霸道总裁爱上我",
        genre="甜宠",
        main_characters=[
            {"name": "苏婉", "description": "女主，重生归来"},
            {"name": "陆霆", "description": "男主，霸道总裁"}
        ],
        plot_outline=[
            "第一章：重生归来",
            "第二章：意外相遇",
            "第三章：误会解除",
        ]
    )
    print(result)
