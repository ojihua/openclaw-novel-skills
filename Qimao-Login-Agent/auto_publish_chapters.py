#!/usr/bin/env python3
"""
七猫小说自动章节发布脚本
自动将《天机秘录》章节发布到七猫小说平台
"""

import sys
import json
import pickle
import time
from pathlib import Path
from datetime import datetime

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent))

# 小说文件路径
NOVEL_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/tianji_milu")
COOKIES_FILE = Path(__file__).parent / ".qimao_cookies.pkl"
CONFIG_FILE = Path(__file__).parent / ".qimao_config.json"


def load_cookies():
    """加载cookies"""
    if COOKIES_FILE.exists():
        with open(COOKIES_FILE, 'rb') as f:
            return pickle.load(f)
    return None


def load_config():
    """加载配置"""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def get_chapter_files():
    """获取章节文件列表"""
    chapters = []
    for i in range(1, 147):  # 已创作146章
        file_path = NOVEL_DIR / f"chapter_{i:03d}.txt"
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            # 提取标题
            title = f"第{i}章"
            lines = content.split('\n')
            for line in lines[:5]:
                if '第' in line and '章' in line:
                    title = line.strip()
                    break
            chapters.append({
                'number': i,
                'title': title,
                'content': content,
                'file': str(file_path)
            })
    return chapters


def prepare_chapters_for_publish():
    """准备发布的章节数据"""
    chapters = get_chapter_files()
    
    print("="*70)
    print(" "*20 + "《天机秘录》章节发布准备")
    print("="*70)
    
    print(f"\n找到 {len(chapters)} 个章节文件")
    
    # 显示前10章和后10章
    print("\n前10章:")
    for ch in chapters[:10]:
        content_preview = ch['content'][:50] + "..." if len(ch['content']) > 50 else ch['content']
        print(f"  第{ch['number']:03d}章: {ch['title'][:30]} ({len(ch['content'])}字)")
    
    if len(chapters) > 20:
        print(f"\n  ... 还有 {len(chapters)-20} 章 ...")
    
    print("\n后10章:")
    for ch in chapters[-10:]:
        print(f"  第{ch['number']:03d}章: {ch['title'][:30]} ({len(ch['content'])}字)")
    
    # 统计总字数
    total_words = sum(len(ch['content']) for ch in chapters)
    print(f"\n总章节数: {len(chapters)}章")
    print(f"总字数: {total_words:,}字节 (约{total_words//3:,}中文字)")
    
    return chapters


def create_publish_summary():
    """创建发布摘要"""
    chapters = get_chapter_files()
    
    summary = {
        'novel_name': '天机秘录',
        'author': '与蝉对话',
        'total_chapters': len(chapters),
        'total_words': sum(len(ch['content']) for ch in chapters),
        'chapters': [
            {
                'number': ch['number'],
                'title': ch['title'],
                'word_count': len(ch['content'])
            }
            for ch in chapters
        ],
        'created_at': datetime.now().isoformat()
    }
    
    # 保存摘要
    summary_file = NOVEL_DIR / "publish_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"\n发布摘要已保存: {summary_file}")
    
    return summary


def main():
    """主函数"""
    print("="*70)
    print(" "*20 + "七猫小说自动发布系统")
    print("="*70)
    
    # 检查登录状态
    cookies = load_cookies()
    config = load_config()
    
    if cookies:
        print(f"\n✓ 已加载登录信息")
        print(f"  Cookies: {len(cookies)} 个")
        if config:
            print(f"  账号: {config.get('phone', '未知')}")
    else:
        print("\n⚠ 未找到登录信息，请先运行登录脚本")
        return
    
    # 准备章节
    chapters = prepare_chapters_for_publish()
    
    # 创建发布摘要
    summary = create_publish_summary()
    
    print("\n" + "="*70)
    print("发布准备完成！")
    print("="*70)
    print("\n请使用 publish_final.py 进行实际发布")
    print("命令: cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent && python publish_final.py")
    print("\n注意: 发布时需要手动完成滑动验证码")
    print("="*70)


if __name__ == '__main__':
    main()
