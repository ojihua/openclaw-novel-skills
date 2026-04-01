#!/usr/bin/env python3
"""
小说写作系统主控制程序
整合多平台Agent、评分系统和题材分析
"""

import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

# 添加路径
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "agents"))
sys.path.insert(0, str(Path(__file__).parent / "evaluator"))

from trend_analyzer import TrendAnalyzer
from evaluator.novel_evaluator import NovelEvaluator
from agents.qidian_agent import QidianNovelAgent
from agents.fanqie_agent import FanqieNovelAgent
from agents.qimao_agent import QimaoNovelAgent


class NovelWriterSystem:
    """小说写作系统"""
    
    def __init__(self):
        self.trend_analyzer = TrendAnalyzer()
        self.evaluator = NovelEvaluator()
        self.agents = {
            "qidian": QidianNovelAgent(),
            "fanqie": FanqieNovelAgent(),
            "qimao": QimaoNovelAgent(),
        }
        self.output_base = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output")
        self.output_base.mkdir(parents=True, exist_ok=True)
    
    def list_hot_genres(self, count: int = 50) -> List[Dict]:
        """列出热门题材"""
        genres = self.trend_analyzer.get_hot_genres(count)
        return [
            {
                "name": g.name,
                "category": g.category,
                "popularity": g.popularity,
                "trend": g.trend,
                "keywords": g.keywords[:5],
            }
            for g in genres
        ]
    
    def list_emerging_genres(self, count: int = 10) -> List[Dict]:
        """列出新兴题材"""
        genres = self.trend_analyzer.get_emerging_genres(count)
        return [
            {
                "name": g.name,
                "popularity": g.popularity,
                "trend": g.trend,
                "keywords": g.keywords,
                "description": g.description,
            }
            for g in genres
        ]
    
    def get_genre_guide(self, genre_name: str) -> str:
        """获取题材写作指南"""
        return self.trend_analyzer.generate_writing_guide(genre_name)
    
    def create_novel(self, platform: str, title: str, genre: str,
                     main_characters: List[Dict],
                     plot_outline: List[str]) -> Dict:
        """创建小说"""
        if platform not in self.agents:
            return {
                "success": False,
                "error": f"不支持的平台: {platform}",
                "supported": list(self.agents.keys())
            }
        
        agent = self.agents[platform]
        result = agent.create_novel(title, genre, main_characters, plot_outline)
        
        return result
    
    def write_chapters(self, platform: str, chapter_count: int = 3,
                       evaluate: bool = True) -> Dict:
        """写作多章节"""
        if platform not in self.agents:
            return {"success": False, "error": f"不支持的平台: {platform}"}
        
        agent = self.agents[platform]
        
        if not agent.novel_config:
            return {"success": False, "error": "请先创建小说"}
        
        chapters_written = []
        previous_content = ""
        
        for i in range(1, chapter_count + 1):
            print(f"正在写作第{i}章...")
            
            # 生成章节
            chapter = agent.generate_chapter(i, previous_content)
            
            # 评分
            if evaluate:
                print(f"  正在评分...")
                chapter = agent.evaluate_chapter(chapter, self.evaluator)
            
            # 写入文件
            file_path = agent.write_chapter(chapter)
            
            # 保存章节
            agent.chapters.append(chapter)
            chapters_written.append({
                "number": i,
                "title": chapter.title,
                "word_count": chapter.word_count,
                "file": file_path,
                "score": chapter.evaluation['total_score'] if chapter.evaluation else None
            })
            
            # 更新前一章内容
            previous_content = chapter.summary
            
            print(f"  完成！字数：{chapter.word_count}，评分：{chapter.evaluation['total_score'] if chapter.evaluation else 'N/A'}")
        
        # 编译完整小说
        novel_file = agent.compile_novel()
        
        # 保存评分报告
        if evaluate:
            report_file = agent.save_evaluation_report()
        
        return {
            "success": True,
            "platform": platform,
            "title": agent.novel_config.title,
            "chapters_written": chapters_written,
            "novel_file": novel_file,
            "evaluation_report": report_file if evaluate else None,
            "progress": agent.get_progress()
        }
    
    def evaluate_novel(self, file_path: str) -> Dict:
        """评估小说文件"""
        try:
            result = self.evaluator.evaluate_file(file_path)
            return {
                "success": True,
                "file": file_path,
                "total_score": result.total_score,
                "writing_level": result.writing_level,
                "ai_degree": result.ai_degree,
                "dimension_scores": result.dimension_scores,
                "suggestions": result.suggestions,
                "summary": result.summary
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def batch_create_novels(self, configs: List[Dict]) -> List[Dict]:
        """批量创建小说"""
        results = []
        
        for config in configs:
            print(f"\n正在创建小说: {config['title']} ({config['platform']})")
            
            # 创建小说
            result = self.create_novel(
                platform=config['platform'],
                title=config['title'],
                genre=config['genre'],
                main_characters=config['main_characters'],
                plot_outline=config['plot_outline']
            )
            
            if result['success']:
                # 写作章节
                write_result = self.write_chapters(
                    platform=config['platform'],
                    chapter_count=config.get('chapter_count', 3),
                    evaluate=config.get('evaluate', True)
                )
                results.append(write_result)
            else:
                results.append(result)
        
        return results
    
    def generate_market_report(self) -> str:
        """生成市场报告"""
        return self.trend_analyzer.get_all_genres_report()
    
    def get_system_status(self) -> Dict:
        """获取系统状态"""
        return {
            "agents": {
                name: {
                    "has_novel": agent.novel_config is not None,
                    "chapters": len(agent.chapters),
                    "progress": agent.get_progress() if agent.novel_config else None
                }
                for name, agent in self.agents.items()
            },
            "output_dir": str(self.output_base),
            "hot_genres_count": len(self.trend_analyzer.hot_genres),
            "emerging_genres_count": len(self.trend_analyzer.emerging_genres),
        }


def demo_create_novels():
    """演示：创建多部小说"""
    system = NovelWriterSystem()
    
    print("="*60)
    print("小说写作系统 - 批量创作演示")
    print("="*60)
    
    # 显示热门题材
    print("\n【热门题材TOP10】")
    hot_genres = system.list_hot_genres(10)
    for i, g in enumerate(hot_genres, 1):
        print(f"{i}. {g['name']} (热度:{g['popularity']}, 趋势:{g['trend']})")
    
    # 显示新兴题材
    print("\n【新兴题材TOP5】")
    emerging = system.list_emerging_genres(5)
    for i, g in enumerate(emerging, 1):
        print(f"{i}. {g['name']} (热度:{g['popularity']})")
        print(f"   {g['description']}")
    
    # 批量创建小说配置
    novel_configs = [
        {
            "platform": "qidian",
            "title": "诡异复苏：我成了诡异调查员",
            "genre": "诡异复苏",
            "main_characters": [
                {"name": "陈默", "description": "主角，诡异调查员，冷静理智"},
                {"name": "林雨", "description": "女主，神秘组织成员"}
            ],
            "plot_outline": [
                "第一章：诡异降临，陈默觉醒能力",
                "第二章：加入调查局，首次任务",
                "第三章：遭遇A级诡异，险死还生",
            ],
            "chapter_count": 3,
            "evaluate": True
        },
        {
            "platform": "fanqie",
            "title": "心声泄露后，我成了团宠",
            "genre": "心声泄露",
            "main_characters": [
                {"name": "苏晚", "description": "女主，心声被听到，可爱软萌"},
                {"name": "顾景深", "description": "男主，能听到女主心声"}
            ],
            "plot_outline": [
                "第一章：心声泄露，社死现场",
                "第二章：顾总竟然能听到我的心声",
                "第三章：误会解除，甜蜜互动",
            ],
            "chapter_count": 3,
            "evaluate": True
        },
        {
            "platform": "qimao",
            "title": "离婚后，我成了豪门千金",
            "genre": "总裁",
            "main_characters": [
                {"name": "苏婉", "description": "女主，离婚后逆袭，马甲众多"},
                {"name": "陆霆", "description": "男主，豪门总裁，宠妻狂魔"}
            ],
            "plot_outline": [
                "第一章：离婚，净身出户",
                "第二章：真实身份曝光，震惊众人",
                "第三章：打脸前夫，收获真爱",
            ],
            "chapter_count": 3,
            "evaluate": True
        },
    ]
    
    # 批量创建
    print("\n" + "="*60)
    print("开始批量创作小说...")
    print("="*60)
    
    results = system.batch_create_novels(novel_configs)
    
    # 显示结果
    print("\n" + "="*60)
    print("创作完成！")
    print("="*60)
    
    for result in results:
        if result['success']:
            print(f"\n✓ 《{result['title']}》")
            print(f"  平台: {result['platform']}")
            print(f"  章节: {len(result['chapters_written'])}")
            print(f"  总字数: {result['progress']['total_words']}")
            print(f"  小说文件: {result['novel_file']}")
            print(f"  评分报告: {result['evaluation_report']}")
            
            # 显示各章节评分
            print("  章节评分:")
            for ch in result['chapters_written']:
                score = ch['score'] if ch['score'] else 'N/A'
                print(f"    第{ch['number']}章: {score}分")
        else:
            print(f"\n✗ 失败: {result.get('error', '未知错误')}")
    
    # 生成市场报告
    print("\n" + "="*60)
    print("生成市场分析报告...")
    print("="*60)
    
    report_path = system.output_base / "market_report.txt"
    report = system.generate_market_report()
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"市场报告已保存: {report_path}")
    
    print("\n" + "="*60)
    print("所有任务完成！")
    print("="*60)
    
    return results


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='小说写作系统')
    parser.add_argument('--demo', action='store_true', help='运行演示')
    parser.add_argument('--list-genres', action='store_true', help='列出热门题材')
    parser.add_argument('--list-emerging', action='store_true', help='列出新兴题材')
    parser.add_argument('--guide', type=str, help='获取题材写作指南')
    parser.add_argument('--evaluate', type=str, help='评估小说文件')
    parser.add_argument('--report', action='store_true', help='生成市场报告')
    
    args = parser.parse_args()
    
    system = NovelWriterSystem()
    
    if args.demo:
        demo_create_novels()
    elif args.list_genres:
        genres = system.list_hot_genres(50)
        print("热门题材TOP50:")
        for i, g in enumerate(genres, 1):
            print(f"{i}. {g['name']} ({g['category']}) - 热度:{g['popularity']}")
    elif args.list_emerging:
        genres = system.list_emerging_genres(10)
        print("新兴题材TOP10:")
        for i, g in enumerate(genres, 1):
            print(f"{i}. {g['name']} - 热度:{g['popularity']}")
            print(f"   {g['description']}")
    elif args.guide:
        guide = system.get_genre_guide(args.guide)
        print(guide)
    elif args.evaluate:
        result = system.evaluate_novel(args.evaluate)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.report:
        report = system.generate_market_report()
        print(report)
    else:
        print("小说写作系统")
        print("使用 --demo 运行演示")
        print("使用 --list-genres 查看热门题材")
        print("使用 --list-emerging 查看新兴题材")
        print("使用 --guide <题材名> 获取写作指南")
        print("使用 --evaluate <文件路径> 评估小说")
        print("使用 --report 生成市场报告")


if __name__ == '__main__':
    main()
