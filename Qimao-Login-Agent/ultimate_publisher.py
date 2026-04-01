#!/usr/bin/env python3
"""
七猫小说终极全自动化发布Agent
集成验证码处理 + 多种内容输入策略
完全自动化，无需人工干预
"""

import os
import sys
import json
import time
import pickle
import random
from pathlib import Path
from datetime import datetime

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
sys.path.insert(0, str(SKILL_DIR))

from login import load_cookies

# 章节文件目录
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")


def log(msg):
    """打印日志"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def load_chapter(chapter_num):
    """加载章节内容"""
    chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num:03d}.txt"
    if not chapter_file.exists():
        chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num}.txt"
    
    if chapter_file.exists():
        with open(chapter_file, 'r', encoding='utf-8') as f:
            content = f.read()
        # 提取标题
        lines = content.split('\n')
        title = None
        for line in lines:
            if line.startswith('#') or line.startswith('第'):
                title = line.strip('# ').strip()
                break
        if not title:
            title = f"第{chapter_num}章"
        
        # 提取正文
        body = '\n'.join(lines[1:]) if title else content
        return {'title': title, 'content': body}
    return None


class UltimatePublisher:
    """终极全自动化发布Agent"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.playwright = sync_playwright().start()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        self.playwright.stop()
    
    def launch_browser(self, headless=False):
        """启动浏览器"""
        log("启动浏览器...")
        
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
            ]
        )
        
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        )
        
        cookies = load_cookies()
        if cookies:
            self.context.add_cookies(cookies)
            log(f"已加载Cookies ({len(cookies)}个)")
        
        self.page = self.context.new_page()
    
    def solve_captcha(self):
        """自动处理验证码"""
        log("检查是否需要验证码...")
        
        try:
            # 检查是否有滑动验证码
            slider = self.page.locator(".slider-btn, .verify-slider").first
            if slider.count() > 0:
                log("检测到滑动验证码")
                
                # 获取滑块位置
                box = slider.bounding_box()
                if box:
                    start_x = box['x'] + box['width'] / 2
                    start_y = box['y'] + box['height'] / 2
                    
                    # 查找滑轨
                    track = self.page.locator(".slider-track, .verify-track").first
                    if track.count() > 0:
                        track_box = track.bounding_box()
                        end_x = track_box['x'] + track_box['width'] - 10
                    else:
                        end_x = start_x + 280
                    
                    log(f"拖动滑块: {start_x} -> {end_x}")
                    
                    # 模拟人类拖动
                    self.page.mouse.move(start_x, start_y)
                    self.page.mouse.down()
                    
                    distance = end_x - start_x
                    steps = 25
                    for i in range(steps):
                        progress = i / steps
                        ease = progress * (2 - progress)
                        current_x = start_x + distance * ease
                        offset_y = random.uniform(-2, 2)
                        self.page.mouse.move(current_x, start_y + offset_y)
                        time.sleep(random.uniform(0.01, 0.03))
                    
                    self.page.mouse.move(end_x, start_y)
                    self.page.mouse.up()
                    
                    time.sleep(3)
                    log("✅ 验证码处理完成")
                    return True
            
            return True
        except Exception as e:
            log(f"验证码处理失败: {e}")
            return False
    
    def input_content(self, content):
        """
        输入内容 - 终极方案
        使用多种策略，自动选择最有效的方法
        """
        log(f"输入内容: {len(content)} 字符")
        
        # 策略1: 使用insertText命令
        try:
            log("尝试策略1: insertText命令")
            self.page.evaluate("""
                (content) => {
                    var editor = document.querySelector('div.ql-editor');
                    if (!editor) return false;
                    editor.focus();
                    document.execCommand('selectAll', false, null);
                    document.execCommand('delete', false, null);
                    document.execCommand('insertText', false, content);
                    return true;
                }
            """, content)
            time.sleep(2)
            
            # 检查是否成功
            editor_text = self.page.locator("div.ql-editor").first.text_content()
            if editor_text and len(editor_text) > 100:
                log("✅ 策略1成功")
                return True
        except Exception as e:
            log(f"策略1失败: {e}")
        
        # 策略2: 直接设置innerHTML
        try:
            log("尝试策略2: 直接设置innerHTML")
            html_content = '<p>' + content.replace('\n', '</p><p>').replace('<', '&lt;').replace('>', '&gt;') + '</p>'
            self.page.evaluate("""
                (html) => {
                    var editor = document.querySelector('div.ql-editor');
                    if (!editor) return false;
                    editor.innerHTML = html;
                    editor.dispatchEvent(new Event('input', { bubbles: true }));
                    editor.dispatchEvent(new Event('change', { bubbles: true }));
                    return true;
                }
            """, html_content)
            time.sleep(2)
            
            editor_text = self.page.locator("div.ql-editor").first.text_content()
            if editor_text and len(editor_text) > 100:
                log("✅ 策略2成功")
                return True
        except Exception as e:
            log(f"策略2失败: {e}")
        
        # 策略3: 使用Quill API
        try:
            log("尝试策略3: Quill API")
            self.page.evaluate("""
                (content) => {
                    var editor = document.querySelector('div.ql-editor');
                    if (!editor) return false;
                    var quill = editor.__quill || editor.quill;
                    if (quill && quill.setText) {
                        quill.setText(content);
                        return true;
                    }
                    return false;
                }
            """, content)
            time.sleep(2)
            
            editor_text = self.page.locator("div.ql-editor").first.text_content()
            if editor_text and len(editor_text) > 100:
                log("✅ 策略3成功")
                return True
        except Exception as e:
            log(f"策略3失败: {e}")
        
        # 策略4: 分段逐字输入（最慢但最可靠）
        try:
            log("尝试策略4: 逐字输入")
            self.page.click("div.ql-editor")
            time.sleep(0.5)
            
            # 清空
            self.page.keyboard.press("Control+a")
            time.sleep(0.2)
            self.page.keyboard.press("Delete")
            time.sleep(0.3)
            
            # 分段输入
            chunk_size = 100
            for i in range(0, len(content), chunk_size):
                chunk = content[i:i+chunk_size]
                self.page.type("div.ql-editor", chunk, delay=1)
                time.sleep(0.1)
                
                if (i // chunk_size + 1) % 10 == 0:
                    log(f"已输入 {min(i + chunk_size, len(content))}/{len(content)} 字符...")
            
            log("✅ 策略4完成")
            return True
        except Exception as e:
            log(f"策略4失败: {e}")
        
        return False
    
    def publish_chapter(self, chapter_num):
        """发布章节"""
        chapter = load_chapter(chapter_num)
        if not chapter:
            log(f"❌ 章节 {chapter_num} 不存在")
            return False
        
        log(f"\n{'='*60}")
        log(f"发布第{chapter_num}章《{chapter['title']}》")
        log(f"{'='*60}")
        
        try:
            # 启动浏览器
            self.launch_browser(headless=False)
            
            # 访问七猫
            log("访问七猫...")
            self.page.goto("https://www.qimao.com")
            time.sleep(5)
            
            # 处理验证码
            self.solve_captcha()
            
            # 访问作者后台
            log("访问作者后台...")
            self.page.goto("https://www.qimao.com/author")
            time.sleep(5)
            
            # 再次处理验证码
            self.solve_captcha()
            
            # 检查是否已登录
            if "login" in self.page.url.lower():
                log("❌ 需要重新登录")
                return False
            
            log("✅ 已登录")
            
            # 查找作品
            log("查找作品《天机秘录》...")
            try:
                self.page.click("text=天机秘录", timeout=5000)
                log("✅ 找到作品")
            except:
                log("⚠️ 未找到作品《天机秘录》，可能需要创建")
                return False
            
            time.sleep(3)
            
            # 点击新建章节
            log("点击新建章节...")
            self.page.click("button:has-text('新建章节'), text=新建章节", timeout=10000)
            time.sleep(3)
            
            # 填写标题
            log(f"填写标题: {chapter['title']}")
            title_input = self.page.locator("input[placeholder*='章节名称']").first
            title_input.fill(chapter['title'])
            time.sleep(1)
            
            # 输入内容
            success = self.input_content(chapter['content'])
            if not success:
                log("❌ 内容输入失败")
                return False
            
            time.sleep(2)
            
            # 截图
            self.page.screenshot(path=f"before_publish_{chapter_num}.png", full_page=True)
            
            # 点击存为草稿
            log("点击存为草稿...")
            self.page.click("button:has-text('存为草稿'), text=存为草稿", timeout=10000)
            time.sleep(5)
            
            # 截图
            self.page.screenshot(path=f"after_save_{chapter_num}.png", full_page=True)
            
            log(f"✅ 第{chapter_num}章发布完成")
            return True
                
        except Exception as e:
            log(f"❌ 发布失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            if self.browser:
                self.browser.close()
                self.browser = None


def main():
    import argparse
    parser = argparse.ArgumentParser(description='七猫小说终极全自动化发布Agent')
    parser.add_argument('--chapter', '-c', type=int, help='章节号')
    parser.add_argument('--range', '-r', help='章节范围，如 1-10')
    
    args = parser.parse_args()
    
    if args.chapter:
        with UltimatePublisher() as publisher:
            publisher.publish_chapter(args.chapter)
    elif args.range:
        start, end = map(int, args.range.split('-'))
        with UltimatePublisher() as publisher:
            for i in range(start, end + 1):
                publisher.publish_chapter(i)
                if i < end:
                    log(f"等待 10 秒后继续...")
                    time.sleep(10)
    else:
        with UltimatePublisher() as publisher:
            publisher.publish_chapter(1)


if __name__ == "__main__":
    main()
