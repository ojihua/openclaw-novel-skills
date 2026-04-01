#!/usr/bin/env python3
"""
书旗小说简化发布脚本
使用Playwright直接操作发布页面
"""
import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("❌ Playwright未安装")
    sys.exit(1)

# 配置
SKILL_DIR = Path(__file__).parent.resolve()
CHAPTER_FILE = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters/chapter_001.txt")

# 书旗作者后台
AUTHOR_URL = 'https://write.shuqi.com/author'
BOOK_ID = "651812"  # 《天机秘录》


def log(msg):
    """打印日志"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def read_chapter():
    """读取章节内容"""
    if not CHAPTER_FILE.exists():
        log(f"❌ 章节文件不存在: {CHAPTER_FILE}")
        return None, None
    
    content = CHAPTER_FILE.read_text(encoding='utf-8')
    
    # 提取标题
    lines = content.split('\n')
    title = "天机阁传人"  # 默认标题
    
    for line in lines[:5]:
        if line.strip() and '第' in line and '章' in line:
            title = line.strip().replace('第1章', '').replace('第一章', '').strip()
            break
    
    # 清理内容
    body = '\n'.join(lines[5:]) if len(lines) > 5 else content
    body = body.strip()
    
    return title, body


def publish_chapter():
    """发布章节"""
    log("=" * 60)
    log("书旗小说发布Agent")
    log("=" * 60)
    
    # 读取章节
    title, content = read_chapter()
    if not content:
        log("❌ 无法读取章节内容")
        return False
    
    log(f"章节标题: {title}")
    log(f"内容长度: {len(content)} 字符")
    
    # 启动浏览器
    log("启动浏览器...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        
        try:
            # 访问作者后台
            log("访问作者后台...")
            page.goto(AUTHOR_URL, wait_until='networkidle', timeout=30000)
            
            # 检查是否需要登录
            if 'login' in page.url or '登录' in page.content():
                log("⚠️ 需要登录，请在浏览器中手动登录")
                log("登录完成后按 Enter 继续...")
                input()
            
            # 等待页面加载
            page.wait_for_timeout(3000)
            
            # 查找作品《天机秘录》
            log("查找作品《天机秘录》...")
            
            # 尝试点击作品
            try:
                # 查找包含"天机秘录"的元素
                book_link = page.locator('text=天机秘录').first
                if book_link.is_visible():
                    book_link.click()
                    log("✅ 点击作品《天机秘录》")
                    page.wait_for_timeout(2000)
            except:
                log("⚠️ 未找到作品，尝试直接访问编辑页面")
            
            # 直接访问章节创建页面
            chapter_url = f"https://write.shuqi.com/bookEdit/{BOOK_ID}?type=chapterCreate"
            log(f"访问章节创建页面...")
            page.goto(chapter_url, wait_until='networkidle', timeout=30000)
            page.wait_for_timeout(3000)
            
            # 填写章节标题
            log("填写章节标题...")
            try:
                title_input = page.locator('input[placeholder*="标题"], input[name*="title"], #title').first
                if title_input.is_visible():
                    title_input.fill(f"第1章 {title}")
                    log("✅ 标题已填写")
                else:
                    log("⚠️ 未找到标题输入框")
            except Exception as e:
                log(f"⚠️ 填写标题失败: {e}")
            
            # 填写章节内容
            log("填写章节内容...")
            try:
                # 尝试多种方式定位内容框
                content_selectors = [
                    'textarea[placeholder*="内容"]',
                    'textarea[name*="content"]',
                    '#content',
                    '.editor textarea',
                    '[contenteditable="true"]'
                ]
                
                content_filled = False
                for selector in content_selectors:
                    try:
                        element = page.locator(selector).first
                        if element.is_visible():
                            element.fill(content)
                            log(f"✅ 内容已填写 (使用 {selector})")
                            content_filled = True
                            break
                    except:
                        continue
                
                if not content_filled:
                    log("⚠️ 未找到内容输入框，请手动填写")
            except Exception as e:
                log(f"⚠️ 填写内容失败: {e}")
            
            # 等待用户确认
            log("\n" + "=" * 60)
            log("请检查页面内容是否正确填写")
            log("确认无误后，请手动点击发布按钮")
            log("按 Enter 结束程序...")
            log("=" * 60)
            input()
            
            log("✅ 发布流程完成")
            return True
            
        except Exception as e:
            log(f"❌ 发布失败: {e}")
            return False
        finally:
            browser.close()


if __name__ == "__main__":
    publish_chapter()
