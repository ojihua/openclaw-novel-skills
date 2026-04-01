#!/usr/bin/env python3
"""
小说创作示例
使用Python API创作一部完整的小说
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from novel_writer_system import NovelWriterSystem


def create_full_novel():
    """创作一部完整的小说"""
    
    system = NovelWriterSystem()
    
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║              开始创作小说                                    ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    
    # 小说配置
    novel_config = {
        "platform": "qidian",
        "title": "诡异复苏：我成了诡异调查员",
        "genre": "诡异复苏",
        "main_characters": [
            {
                "name": "陈默",
                "description": "主角，25岁，前刑警，因意外获得'诡异视觉'能力，能看到常人看不到的诡异痕迹。性格冷静理智，观察力敏锐。"
            },
            {
                "name": "林雨",
                "description": "女主，23岁，神秘组织'守夜人'成员，擅长诡异收容。外表冷漠，内心善良，对陈默的能力很感兴趣。"
            },
            {
                "name": "老张",
                "description": "配角，50岁，守夜人资深调查员，陈默的导师。经验丰富，见多识广，是团队的定海神针。"
            }
        ],
        "plot_outline": [
            "第一章：诡异降临，陈默觉醒诡异视觉，目睹第一起诡异事件",
            "第二章：加入守夜人组织，接受培训，了解诡异世界真相",
            "第三章：首次任务，处理D级诡异事件，展现能力",
            "第四章：遭遇意外，发现诡异事件背后另有隐情",
            "第五章：深入调查，揭开诡异复苏的真相一角"
        ]
    }
    
    print(f"小说名称: 《{novel_config['title']}》")
    print(f"平台: {novel_config['platform']}")
    print(f"类型: {novel_config['genre']}")
    print(f"计划章节: {len(novel_config['plot_outline'])}")
    print()
    
    # 创建小说
    print("[1/5] 创建小说配置...")
    result = system.create_novel(
        platform=novel_config['platform'],
        title=novel_config['title'],
        genre=novel_config['genre'],
        main_characters=novel_config['main_characters'],
        plot_outline=novel_config['plot_outline']
    )
    
    if not result['success']:
        print(f"创建失败: {result.get('error', '未知错误')}")
        return
    
    print(f"✓ 小说创建成功: {result['output_dir']}")
    print()
    
    # 写作章节
    print("[2/5] 开始写作章节...")
    write_result = system.write_chapters(
        platform=novel_config['platform'],
        chapter_count=len(novel_config['plot_outline']),
        evaluate=True
    )
    
    if not write_result['success']:
        print(f"写作失败: {write_result.get('error', '未知错误')}")
        return
    
    print(f"✓ 写作完成: {len(write_result['chapters_written'])} 章")
    print()
    
    # 显示评分
    print("[3/5] 评分结果:")
    print("-" * 60)
    for ch in write_result['chapters_written']:
        score = ch['score'] if ch['score'] else 'N/A'
        print(f"第{ch['number']}章: {score}分 | {ch['word_count']}字")
    print("-" * 60)
    print(f"总字数: {write_result['progress']['total_words']}")
    print(f"平均评分: {sum(ch.get('score', 0) or 0 for ch in write_result['chapters_written']) / len(write_result['chapters_written']):.2f}")
    print()
    
    # 文件位置
    print("[4/5] 生成文件:")
    print(f"✓ 完整小说: {write_result['novel_file']}")
    print(f"✓ 评分报告: {write_result['evaluation_report']}")
    print()
    
    # 读取并显示第一章内容
    print("[5/5] 第一章预览:")
    print("=" * 60)
    chapter_1_file = Path(write_result['novel_file']).parent / "chapter_001.txt"
    if chapter_1_file.exists():
        with open(chapter_1_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # 显示前500字
            print(content[:500] + "..." if len(content) > 500 else content)
    print("=" * 60)
    
    print()
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║              小说创作完成！                                  ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    print("📖 小说信息:")
    print(f"   标题: 《{novel_config['title']}》")
    print(f"   章节: {len(write_result['chapters_written'])}")
    print(f"   字数: {write_result['progress']['total_words']}")
    print(f"   位置: {write_result['novel_file']}")
    print()
    print("📊 评分统计:")
    scores = [ch.get('score', 0) for ch in write_result['chapters_written'] if ch.get('score')]
    if scores:
        print(f"   平均分: {sum(scores)/len(scores):.2f}")
        print(f"   最高分: {max(scores):.2f}")
        print(f"   最低分: {min(scores):.2f}")
    print()
    print("✨ 创作建议:")
    print("   - 根据评分报告优化后续章节")
    print("   - 关注AI痕迹度，保持自然流畅")
    print("   - 增加爽点和悬念设置")
    print()


if __name__ == '__main__':
    create_full_novel()
