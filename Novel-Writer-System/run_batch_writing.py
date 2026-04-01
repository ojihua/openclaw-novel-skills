#!/usr/bin/env python3
"""
批量小说写作脚本
同时创建多部小说，覆盖热门题材
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from novel_writer_system import NovelWriterSystem
from trend_analyzer import TrendAnalyzer


def create_novels_by_genre(system: NovelWriterSystem, genres: list, chapters_per_novel: int = 3):
    """
    根据题材批量创建小说
    
    Args:
        system: NovelWriterSystem实例
        genres: 题材列表
        chapters_per_novel: 每部小说的章节数
    """
    print(f"\n计划创建 {len(genres)} 部小说，每部 {chapters_per_novel} 章\n")
    
    # 平台分配
    platforms = ["qidian", "fanqie", "qimao"]
    
    configs = []
    for i, genre in enumerate(genres):
        platform = platforms[i % 3]
        
        # 根据题材生成配置
        config = generate_novel_config(genre, platform)
        config["chapter_count"] = chapters_per_novel
        config["evaluate"] = True
        
        configs.append(config)
        genre_name = genre.name if hasattr(genre, 'name') else genre['name']
        print(f"[{i+1}/{len(genres)}] 准备创建: 《{config['title']}》({platform}) - {genre_name}")
    
    print("\n" + "="*60)
    print("开始批量创作...")
    print("="*60 + "\n")
    
    # 批量创建
    results = system.batch_create_novels(configs)
    
    # 显示结果
    print("\n" + "="*60)
    print("创作完成总结")
    print("="*60 + "\n")
    
    success_count = 0
    total_words = 0
    avg_scores = []
    
    for i, result in enumerate(results):
        if result['success']:
            success_count += 1
            total_words += result['progress']['total_words']
            
            # 计算平均分
            scores = [ch['score'] for ch in result['chapters_written'] if ch['score']]
            avg_score = sum(scores) / len(scores) if scores else 0
            avg_scores.append(avg_score)
            
            print(f"✓ 《{result['title']}》")
            print(f"  平台: {result['platform']}")
            print(f"  章节: {len(result['chapters_written'])}")
            print(f"  字数: {result['progress']['total_words']}")
            print(f"  均分: {avg_score:.2f}")
            print(f"  文件: {result['novel_file']}")
            print()
        else:
            print(f"✗ 失败: {result.get('error', '未知错误')}")
            print()
    
    # 总体统计
    print("="*60)
    print("总体统计")
    print("="*60)
    print(f"成功: {success_count}/{len(genres)}")
    print(f"总字数: {total_words}")
    print(f"平均评分: {sum(avg_scores)/len(avg_scores):.2f}" if avg_scores else "N/A")
    print(f"输出目录: {system.output_base}")
    
    return results


def generate_novel_config(genre, platform: str) -> dict:
    """根据题材生成小说配置"""
    
    # 处理GenreTrend对象或字典
    if hasattr(genre, 'name'):
        genre_name = genre.name
        keywords = genre.keywords
    else:
        genre_name = genre['name']
        keywords = genre['keywords']
    
    # 根据题材生成标题
    title_templates = {
        "诡异复苏": ["诡异复苏：我成了{role}", "诡异降临：{action}", "诡异时代：{title}"],
        "模拟器流": ["{name}模拟器", "我的人生模拟器", "重开模拟器：{action}"],
        "霸道总裁": ["霸道总裁：{action}", "总裁的{role}", "豪门总裁：{title}"],
        "重生逆袭": ["重生之{action}", "重生：{title}", "回到{time}：{action}"],
        "系统流": ["{name}系统", "开局{action}", "系统：{title}"],
        "马甲文": ["{role}的马甲掉了", "掉马后我成了{role}", "马甲：{title}"],
        "团宠": ["团宠{role}", "被{group}宠上天", "全家团宠：{title}"],
        "先婚后爱": ["先婚后爱：{title}", "契约婚姻：{action}", "闪婚后：{title}"],
    }
    
    # 默认标题模板
    default_templates = ["{name}：{action}", "{title}", "{action}：{name}"]
    templates = title_templates.get(genre_name, default_templates)
    
    import random
    template = random.choice(templates)
    
    # 填充模板
    fill_data = {
        "name": genre_name,
        "role": random.choice(["调查员", "天选者", "主角", "大佬", "千金"]),
        "action": random.choice(["逆袭", "打脸", "崛起", "归来", "称霸"]),
        "title": random.choice(["传奇", "传说", "故事", "人生", "之路"]),
        "time": random.choice(["十年前", "二十年前", "三年前"]),
        "group": random.choice(["全家", "哥哥们", "大佬们", "男神们"]),
    }
    
    title = template.format(**fill_data)
    
    # 生成人物
    characters = generate_characters(genre_name)
    
    # 生成大纲
    outline = generate_outline(genre_name)
    
    return {
        "platform": platform,
        "title": title,
        "genre": genre_name,
        "main_characters": characters,
        "plot_outline": outline,
    }


def generate_characters(genre: str) -> list:
    """根据题材生成人物"""
    
    character_templates = {
        "都市": [
            {"name": "林凡", "description": "主角，冷静睿智"},
            {"name": "苏婉", "description": "女主，冰山美人"},
        ],
        "玄幻": [
            {"name": "萧炎", "description": "主角，天赋异禀"},
            {"name": "薰儿", "description": "女主，神秘背景"},
        ],
        "言情": [
            {"name": "苏晚", "description": "女主，坚强独立"},
            {"name": "顾景深", "description": "男主，霸道深情"},
        ],
        "悬疑": [
            {"name": "陈默", "description": "主角，敏锐冷静"},
            {"name": "林雨", "description": "助手，聪明机智"},
        ],
    }
    
    # 根据题材关键词匹配
    for key, chars in character_templates.items():
        if key in genre:
            return chars
    
    # 默认人物
    return [
        {"name": "主角", "description": "主角，能力出众"},
        {"name": "配角", "description": "重要配角"},
    ]


def generate_outline(genre: str) -> list:
    """根据题材生成大纲"""
    
    outline_templates = {
        "诡异复苏": [
            "第一章：诡异降临，主角觉醒能力",
            "第二章：加入调查局，首次接触诡异",
            "第三章：遭遇危机，险死还生",
        ],
        "模拟器流": [
            "第一章：获得模拟器，首次模拟",
            "第二章：模拟人生，获得奖励",
            "第三章：现实应用，能力觉醒",
        ],
        "霸道总裁": [
            "第一章：意外相遇，误会开始",
            "第二章：契约婚姻，各取所需",
            "第三章：日久生情，心动萌芽",
        ],
        "重生逆袭": [
            "第一章：重生归来，改变命运",
            "第二章：打脸仇人，收获信任",
            "第三章：事业起步，崭露头角",
        ],
        "系统流": [
            "第一章：觉醒系统，新手任务",
            "第二章：完成任务，获得奖励",
            "第三章：能力展现，震惊众人",
        ],
    }
    
    for key, outline in outline_templates.items():
        if key in genre:
            return outline
    
    # 默认大纲
    return [
        "第一章：故事开始，主角登场",
        "第二章：遭遇挑战，展现能力",
        "第三章：克服困难，获得成长",
    ]


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='批量小说写作')
    parser.add_argument('--count', '-c', type=int, default=5, 
                       help='创作小说数量 (默认: 5)')
    parser.add_argument('--chapters', '-n', type=int, default=3,
                       help='每部小说章节数 (默认: 3)')
    parser.add_argument('--hot', action='store_true',
                       help='使用热门题材')
    parser.add_argument('--emerging', action='store_true',
                       help='使用新兴题材')
    parser.add_argument('--mixed', action='store_true',
                       help='混合使用热门和新兴题材')
    parser.add_argument('--genre', type=str,
                       help='指定特定题材')
    
    args = parser.parse_args()
    
    system = NovelWriterSystem()
    analyzer = TrendAnalyzer()
    
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║              批量小说写作系统                                 ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    
    # 选择题材
    if args.genre:
        # 指定题材
        genre_info = analyzer.analyze_genre(args.genre)
        if genre_info:
            genres = [genre_info] * args.count
        else:
            print(f"未找到题材: {args.genre}")
            return
    elif args.emerging:
        # 新兴题材
        genres = analyzer.get_emerging_genres(args.count)
    elif args.mixed:
        # 混合题材
        hot = analyzer.get_hot_genres(args.count // 2 + args.count % 2)
        emerging = analyzer.get_emerging_genres(args.count // 2)
        genres = hot + emerging
    else:
        # 默认热门题材
        genres = analyzer.get_hot_genres(args.count)
    
    # 开始创作
    results = create_novels_by_genre(system, genres, args.chapters)
    
    print("\n" + "="*60)
    print("批量创作完成！")
    print("="*60)


if __name__ == '__main__':
    main()
