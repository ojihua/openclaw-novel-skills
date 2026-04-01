#!/usr/bin/env python3
"""
《天机秘录》批量章节生成器
生成更多章节内容
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from tianji_agent import TianJiAgent

def main():
    """生成更多章节"""
    print("="*70)
    print(" "*20 + "《天机秘录》批量生成器")
    print("="*70)
    
    # 创建Agent
    agent = TianJiAgent()
    
    # 加载已有章节
    output_dir = Path(__file__).parent / "output" / "tianji_milu"
    
    # 检查已有章节
    existing_chapters = sorted(output_dir.glob("chapter_*.txt"))
    start_chapter = len(existing_chapters) + 1
    
    print(f"\n已有章节: {len(existing_chapters)}章")
    print(f"从第{start_chapter}章开始生成")
    
    # 询问生成多少章
    try:
        num_chapters = int(input("\n请输入要生成的章节数 (建议1-5): ") or "3")
    except:
        num_chapters = 3
    
    print(f"\n开始生成第{start_chapter}章到第{start_chapter + num_chapters - 1}章...")
    print("="*70)
    
    total_words = 0
    
    for i in range(start_chapter, start_chapter + num_chapters):
        print(f"\n生成第{i}章...")
        
        try:
            chapter = agent.generate_chapter(i)
            agent.chapters.append(chapter)
            
            # 写入文件
            file_path = agent.write_chapter(chapter)
            
            print(f"✓ 第{i}章完成: {chapter.title}")
            print(f"  字数: {chapter.word_count}")
            print(f"  文件: {file_path}")
            
            total_words += chapter.word_count
            
        except Exception as e:
            print(f"✗ 第{i}章生成失败: {e}")
            import traceback
            traceback.print_exc()
    
    # 重新编译完整小说
    print("\n" + "="*70)
    print("重新编译完整小说...")
    novel_path = agent.compile_novel()
    print(f"✓ 小说已更新: {novel_path}")
    
    # 显示统计
    print("\n" + "="*70)
    print("生成统计:")
    print("="*70)
    print(f"本次生成: {num_chapters}章")
    print(f"本次字数: {total_words}字")
    print(f"平均每章: {total_words // num_chapters}字")
    
    # 总进度
    all_chapters = list(output_dir.glob("chapter_*.txt"))
    total_size = sum(f.stat().st_size for f in all_chapters)
    
    print(f"\n总章节数: {len(all_chapters)}章")
    print(f"总字数: {total_size}字符")
    
    print("\n" + "="*70)
    print("✓ 生成完成！")
    print("="*70)


if __name__ == '__main__':
    main()
