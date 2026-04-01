#!/usr/bin/env python3
"""
起点中文网小说写作Agent
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from base_agent import BaseNovelAgent, NovelConfig, Chapter
from typing import Dict, List


class QidianNovelAgent(BaseNovelAgent):
    """起点中文网小说写作Agent"""
    
    def __init__(self, output_dir: str = None):
        if output_dir is None:
            output_dir = "/app/working/workspaces/default/active_skills/Novel-Writer-System/output/qidian"
        super().__init__("起点中文网写作Agent", output_dir)
        
        # 起点风格特点
        self.style_features = {
            "chapter_length": 3000,  # 每章3000字左右
            "hook_frequency": 3,  # 每章至少3个钩子
            "cliffhanger_required": True,  # 必须章末悬念
            "dialogue_ratio": 0.3,  # 对话占比30%
            "pacing": "fast",  # 快节奏
            "satisfaction_points": 5,  # 每章至少5个爽点
        }
    
    def create_novel(self, title: str, genre: str, 
                     main_characters: List[Dict],
                     plot_outline: List[str]) -> Dict:
        """创建起点风格小说"""
        config = NovelConfig(
            title=title,
            genre=genre,
            target_word_count=100000,  # 10万字起步
            chapter_count=30,  # 30章
            words_per_chapter=3000,
            main_characters=main_characters,
            plot_outline=plot_outline,
            style="快节奏、爽文、升级流",
            tone="热血、励志",
            keywords=self._get_genre_keywords(genre)
        )
        
        return super().create_novel(config)
    
    def _get_genre_keywords(self, genre: str) -> List[str]:
        """获取类型关键词"""
        keywords_map = {
            "玄幻": ["修炼", "境界", "突破", "功法", "灵力", "天材地宝", "秘境"],
            "都市": ["逆袭", "打脸", "系统", "神豪", "医术", "兵王", "校花"],
            "科幻": ["星际", "机甲", "基因", "进化", "末世", "基地", "科技"],
            "历史": ["权谋", "争霸", "科举", "改革", "统一", "王朝", "名将"],
            "悬疑": ["推理", "破案", "诡异", "真相", "反转", "线索", "凶手"],
        }
        return keywords_map.get(genre, ["爽点", "打脸", "升级", "逆袭"])
    
    def generate_chapter(self, chapter_number: int, 
                         previous_content: str = "") -> Chapter:
        """生成起点风格章节"""
        # 获取本章大纲
        outline = self.novel_config.plot_outline[chapter_number - 1] \
                  if chapter_number <= len(self.novel_config.plot_outline) else ""
        
        # 构建写作提示
        prompt = self._build_chapter_prompt(chapter_number, outline, previous_content)
        
        # 这里应该调用AI模型生成内容
        # 为了演示，生成示例内容
        content = self._generate_sample_content(chapter_number, outline)
        
        # 创建章节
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
    
    def _build_chapter_prompt(self, chapter_number: int, 
                              outline: str, previous: str) -> str:
        """构建章节写作提示"""
        return f"""请为起点中文网创作第{chapter_number}章，要求：

【小说信息】
标题：{self.novel_config.title}
类型：{self.novel_config.genre}
风格：{self.novel_config.style}

【本章大纲】
{outline}

【写作要求】
1. 字数：3000字左右
2. 节奏：快节奏，每章至少5个爽点
3. 结构：开头抓人→发展→高潮→悬念
4. 对话：占比30%左右，生动自然
5. 章末：必须留下悬念
6. 避免：AI常用句式，保持自然流畅

【关键词】
{', '.join(self.novel_config.keywords)}

【前一章摘要】
{previous}

请直接输出章节内容，不要包含任何说明文字。
"""
    
    def _generate_sample_content(self, chapter_number: int, outline: str) -> str:
        """生成示例内容（实际使用时替换为AI生成）"""
        # 这里只是示例，实际应该调用AI模型
        content = f"""（这是第{chapter_number}章的示例内容框架）

【开篇钩子】
清晨的阳光透过窗帘洒进房间，林凡猛然睁开眼睛。

昨晚那个梦...

他摸了摸胸口，那里还残留着一丝温热。

"不是梦！"

林凡一个翻身坐起，眼中精光闪烁。

【情节发展】
（根据大纲：{outline}展开情节）

【高潮部分】
冲突升级，主角展现实力...

【章末悬念】
就在这时，门外传来一阵急促的脚步声...

"少爷，不好了！"

林凡眉头一皱，心中升起一股不祥的预感。

难道...

（本章完）
"""
        return content
    
    def _generate_summary(self, content: str) -> str:
        """生成章节摘要"""
        # 提取前100字作为摘要
        return content[:100] + "..." if len(content) > 100 else content
    
    def _extract_hooks(self, content: str) -> List[str]:
        """提取章节钩子"""
        hooks = []
        lines = content.split('\n')
        for line in lines:
            if any(marker in line for marker in ['突然', '竟然', '没想到', '震惊', '不可思议']):
                hooks.append(line.strip())
        return hooks[:3]  # 返回前3个钩子
    
    def _generate_cliffhanger(self, content: str, chapter_number: int) -> str:
        """生成章末悬念"""
        return f"第{chapter_number}章结束，关键转折即将发生..."
    
    def get_platform_requirements(self) -> Dict:
        """获取起点中文网要求"""
        return {
            "platform": "起点中文网",
            "min_chapter_words": 2000,
            "recommended_chapter_words": 3000,
            "update_frequency": "每天至少1章",
            "contract_requirement": "10万字可申请签约",
            "recommendation": "稳定更新，质量优先",
            "style": "快节奏、爽文、升级流",
            "avoid": "虐主、绿帽、政治敏感",
        }


if __name__ == '__main__':
    # 测试
    agent = QidianNovelAgent()
    
    # 创建小说
    result = agent.create_novel(
        title="都市神医归来",
        genre="都市",
        main_characters=[
            {"name": "林凡", "description": "主角，神医传人"},
            {"name": "苏婉", "description": "女主，冰山总裁"}
        ],
        plot_outline=[
            "第一章：林凡获得传承",
            "第二章：救治苏婉",
            "第三章：打脸富二代",
        ]
    )
    
    print(result)
