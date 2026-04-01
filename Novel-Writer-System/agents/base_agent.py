#!/usr/bin/env python3
"""
小说写作Agent基类
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class NovelConfig:
    """小说配置"""
    title: str
    genre: str
    target_word_count: int  # 目标字数
    chapter_count: int  # 章节数
    words_per_chapter: int  # 每章字数
    main_characters: List[Dict]  # 主要人物
    plot_outline: List[str]  # 情节大纲
    style: str  # 写作风格
    tone: str  # 基调
    keywords: List[str]  # 关键词
    

@dataclass
class Chapter:
    """章节"""
    number: int
    title: str
    content: str
    word_count: int
    summary: str
    hooks: List[str]  # 本章钩子
    cliffhanger: str  # 章末悬念
    evaluation: Optional[Dict] = None  # 评分结果


class BaseNovelAgent:
    """小说写作Agent基类"""
    
    def __init__(self, agent_name: str, output_dir: str):
        self.agent_name = agent_name
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.novel_config: Optional[NovelConfig] = None
        self.chapters: List[Chapter] = []
        self.current_chapter = 0
        
    def create_novel(self, config: NovelConfig) -> Dict:
        """创建新小说"""
        self.novel_config = config
        self.chapters = []
        self.current_chapter = 0
        
        # 保存配置
        config_path = self.output_dir / "config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(asdict(config), f, ensure_ascii=False, indent=2)
        
        return {
            "success": True,
            "agent": self.agent_name,
            "title": config.title,
            "output_dir": str(self.output_dir),
            "message": f"小说《{config.title}》创建成功"
        }
    
    def generate_chapter(self, chapter_number: int, 
                         previous_content: str = "") -> Chapter:
        """
        生成章节内容 - 子类需要重写此方法
        
        Args:
            chapter_number: 章节号
            previous_content: 前一章内容摘要
        
        Returns:
            Chapter: 生成的章节
        """
        raise NotImplementedError("子类必须实现generate_chapter方法")
    
    def write_chapter(self, chapter: Chapter) -> str:
        """将章节写入文件"""
        # 创建章节文件
        chapter_file = self.output_dir / f"chapter_{chapter.number:03d}.txt"
        
        content = f"""第{chapter.number}章 {chapter.title}

{chapter.content}

---
【本章信息】
字数：{chapter.word_count}
摘要：{chapter.summary}
悬念：{chapter.cliffhanger}
"""
        
        with open(chapter_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return str(chapter_file)
    
    def compile_novel(self) -> str:
        """编译完整小说"""
        if not self.chapters:
            return ""
        
        # 创建完整小说文件
        novel_file = self.output_dir / f"{self.novel_config.title}.txt"
        
        with open(novel_file, 'w', encoding='utf-8') as f:
            # 标题
            f.write(f"《{self.novel_config.title}》\n")
            f.write(f"类型：{self.novel_config.genre}\n")
            f.write(f"总字数：{sum(c.word_count for c in self.chapters)}\n")
            f.write(f"章节数：{len(self.chapters)}\n")
            f.write("="*60 + "\n\n")
            
            # 人物介绍
            f.write("【主要人物】\n")
            for char in self.novel_config.main_characters:
                f.write(f"{char.get('name', '未知')}: {char.get('description', '')}\n")
            f.write("\n" + "="*60 + "\n\n")
            
            # 所有章节
            for chapter in self.chapters:
                f.write(f"第{chapter.number}章 {chapter.title}\n\n")
                f.write(chapter.content)
                f.write("\n\n" + "="*60 + "\n\n")
        
        return str(novel_file)
    
    def get_progress(self) -> Dict:
        """获取写作进度"""
        if not self.novel_config:
            return {"status": "未开始", "progress": 0}
        
        total_chapters = self.novel_config.chapter_count
        completed = len(self.chapters)
        progress = (completed / total_chapters * 100) if total_chapters > 0 else 0
        
        total_words = sum(c.word_count for c in self.chapters)
        
        return {
            "status": "写作中" if completed < total_chapters else "已完成",
            "progress": round(progress, 2),
            "completed_chapters": completed,
            "total_chapters": total_chapters,
            "total_words": total_words,
            "target_words": self.novel_config.target_word_count
        }
    
    def evaluate_chapter(self, chapter: Chapter, evaluator) -> Chapter:
        """评估章节"""
        result = evaluator.evaluate(chapter.content, chapter.title, self.novel_config.genre)
        
        chapter.evaluation = {
            "total_score": result.total_score,
            "ai_degree": result.ai_degree,
            "writing_level": result.writing_level,
            "dimension_scores": result.dimension_scores,
            "suggestions": result.suggestions
        }
        
        return chapter
    
    def save_evaluation_report(self) -> str:
        """保存评分报告"""
        if not self.chapters:
            return ""
        
        report_file = self.output_dir / "evaluation_report.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"《{self.novel_config.title}》评分报告\n")
            f.write("="*60 + "\n\n")
            
            total_score = 0
            total_ai = 0
            
            for chapter in self.chapters:
                if chapter.evaluation:
                    f.write(f"第{chapter.number}章 {chapter.title}\n")
                    f.write(f"  综合评分: {chapter.evaluation['total_score']}\n")
                    f.write(f"  AI痕迹: {chapter.evaluation['ai_degree']}%\n")
                    f.write(f"  写作水平: {chapter.evaluation['writing_level']}\n")
                    f.write("\n")
                    
                    total_score += chapter.evaluation['total_score']
                    total_ai += chapter.evaluation['ai_degree']
            
            # 总体评价
            avg_score = total_score / len(self.chapters) if self.chapters else 0
            avg_ai = total_ai / len(self.chapters) if self.chapters else 0
            
            f.write("\n" + "="*60 + "\n")
            f.write("【总体评价】\n")
            f.write(f"平均评分: {round(avg_score, 2)}\n")
            f.write(f"平均AI度: {round(avg_ai, 2)}%\n")
        
        return str(report_file)
