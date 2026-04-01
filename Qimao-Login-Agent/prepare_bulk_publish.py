#!/usr/bin/env python3
"""
准备七猫小说批量发布数据
将章节整理为适合批量上传的格式
"""

import json
from pathlib import Path
from datetime import datetime

NOVEL_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/tianji_milu")
OUTPUT_DIR = Path(__file__).parent / "publish_data"
OUTPUT_DIR.mkdir(exist_ok=True)


def extract_chapter_data(file_path):
    """提取章节数据"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取标题
    title = None
    lines = content.split('\n')
    for line in lines:
        line = line.strip()
        if line.startswith('第') and '章' in line:
            title = line
            break
    
    if not title:
        # 从文件名提取
        num = int(file_path.stem.split('_')[1])
        title = f"第{num}章"
    
    # 清理内容（移除章节标题行）
    content_lines = []
    for line in lines:
        if line.strip() and not (line.strip().startswith('第') and '章' in line and len(line.strip()) < 50):
            content_lines.append(line)
    
    clean_content = '\n'.join(content_lines).strip()
    
    return {
        'title': title,
        'content': clean_content,
        'word_count': len(clean_content)
    }


def prepare_bulk_data():
    """准备批量发布数据"""
    print("="*70)
    print(" "*20 + "准备批量发布数据")
    print("="*70)
    
    chapters = []
    for i in range(1, 147):  # 1-146章
        file_path = NOVEL_DIR / f"chapter_{i:03d}.txt"
        if file_path.exists():
            ch_data = extract_chapter_data(file_path)
            ch_data['number'] = i
            chapters.append(ch_data)
            if i <= 5 or i >= 142:  # 只显示前5章和后5章
                print(f"✓ 第{i:03d}章: {ch_data['title'][:30]} ({ch_data['word_count']}字)")
        else:
            print(f"✗ 第{i:03d}章: 文件不存在")
    
    print(f"\n共处理 {len(chapters)} 章")
    
    # 保存为JSON格式
    bulk_data = {
        'novel_name': '天机秘录',
        'author': '与蝉对话',
        'total_chapters': len(chapters),
        'total_words': sum(ch['word_count'] for ch in chapters),
        'created_at': datetime.now().isoformat(),
        'chapters': chapters
    }
    
    json_file = OUTPUT_DIR / "bulk_publish_data.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(bulk_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ 批量数据已保存: {json_file}")
    
    # 同时保存为文本格式（每章一个文件，方便复制粘贴）
    text_dir = OUTPUT_DIR / "chapters_text"
    text_dir.mkdir(exist_ok=True)
    
    for ch in chapters:
        ch_file = text_dir / f"chapter_{ch['number']:03d}.txt"
        with open(ch_file, 'w', encoding='utf-8') as f:
            f.write(f"{ch['title']}\n\n")
            f.write(ch['content'])
    
    print(f"✓ 章节文本已保存到: {text_dir}")
    
    # 创建一个合并文件（用于整体查看）
    merged_file = OUTPUT_DIR / "天机秘录_完整版.txt"
    with open(merged_file, 'w', encoding='utf-8') as f:
        f.write("《天机秘录》\n")
        f.write("作者：与蝉对话\n")
        f.write(f"总章节：{len(chapters)}章\n")
        f.write(f"总字数：{sum(ch['word_count'] for ch in chapters):,}字\n")
        f.write("="*50 + "\n\n")
        
        for ch in chapters:
            f.write(f"\n{ch['title']}\n")
            f.write("="*50 + "\n\n")
            f.write(ch['content'])
            f.write("\n\n")
    
    print(f"✓ 合并文件已保存: {merged_file}")
    
    # 创建发布清单
    manifest = {
        'novel_name': '天机秘录',
        'author': '与蝉对话',
        'platform': '七猫小说',
        'total_chapters': len(chapters),
        'total_words': sum(ch['word_count'] for ch in chapters),
        'estimated_chinese_words': sum(ch['word_count'] for ch in chapters) // 3,
        'chapter_files': [f"chapter_{ch['number']:03d}.txt" for ch in chapters],
        'created_at': datetime.now().isoformat(),
        'publish_ready': True
    }
    
    manifest_file = OUTPUT_DIR / "publish_manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 发布清单已保存: {manifest_file}")
    
    print("\n" + "="*70)
    print("准备完成！")
    print("="*70)
    print(f"\n数据目录: {OUTPUT_DIR}")
    print(f"\n文件说明:")
    print(f"  - bulk_publish_data.json: 批量发布数据(JSON格式)")
    print(f"  - chapters_text/: 章节文本文件(每章一个)")
    print(f"  - 天机秘录_完整版.txt: 合并完整版")
    print(f"  - publish_manifest.json: 发布清单")
    print("="*70)
    
    return bulk_data


if __name__ == '__main__':
    prepare_bulk_data()
