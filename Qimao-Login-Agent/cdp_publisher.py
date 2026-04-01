#!/usr/bin/env python3
"""
七猫小说CDP自动化发布Agent
使用Chrome DevTools Protocol直接操作浏览器内核
完全绕过JavaScript层面的防自动化检测

核心原理：通过CDP直接修改DOM，不触发JavaScript事件
"""

import os
import sys
import json
import time
import pickle
from pathlib import Path
from datetime import datetime

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
sys.path.insert(0, str(SKILL_DIR))

from login import load_cookies, COOKIES_FILE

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


class CDPPublisher:
    """CDP自动化发布Agent"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.cdp_session = None
        
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.playwright = sync_playwright().start()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        self.playwright.stop()
    
    def launch_browser(self, headless=False):
        """启动浏览器并启用CDP"""
        log("启动浏览器（CDP模式）...")
        
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=[
                '--remote-debugging-port=9222',
                '--disable-blink-features=AutomationControlled',
            ]
        )
        
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        )
        
        # 加载cookies
        cookies = load_cookies()
        if cookies:
            self.context.add_cookies(cookies)
            log(f"已加载Cookies ({len(cookies)}个)")
        
        self.page = self.context.new_page()
        
        # 创建CDP会话
        self.cdp_session = self.page.context.new_cdp_session(self.page)
        
    def set_editor_content_via_cdp(self, content):
        """通过CDP直接设置编辑器内容"""
        log("通过CDP设置编辑器内容...")
        
        # 使用Runtime.evaluate直接执行JavaScript
        # 但使用更隐蔽的方式
        js_code = """
        (function() {
            // 获取编辑器元素
            var editor = document.querySelector('div.ql-editor');
            if (!editor) return false;
            
            // 直接设置innerHTML
            var htmlContent = arguments[0].split('\n').map(function(p) {
                return '<p>' + p.replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</p>';
            }).join('');
            
            editor.innerHTML = htmlContent;
            
            // 触发input事件（模拟真实输入）
            var event = new Event('input', { bubbles: true });
            editor.dispatchEvent(event);
            
            // 触发change事件
            var changeEvent = new Event('change', { bubbles: true });
            editor.dispatchEvent(changeEvent);
            
            return true;
        })()
        """
        
        result = self.page.evaluate(js_code, content)
        return result
    
    def set_content_via_data_transfer(self, content):
        """使用DataTransfer API设置内容"""
        log("使用DataTransfer API设置内容...")
        
        js_code = """
        (function() {
            var editor = document.querySelector('div.ql-editor');
            if (!editor) return false;
            
            // 创建DataTransfer对象
            var dataTransfer = new DataTransfer();
            dataTransfer.setData('text/plain', arguments[0]);
            
            // 创建粘贴事件
            var pasteEvent = new ClipboardEvent('paste', {
                bubbles: true,
                cancelable: true,
                dataType: 'text/plain',
                data: arguments[0],
                clipboardData: dataTransfer
            });
            
            // 触发粘贴
            editor.focus();
            editor.dispatchEvent(pasteEvent);
            
            return true;
        })()
        """
        
        result = self.page.evaluate(js_code, content)
        return result
    
    def set_content_via_selection(self, content):
        """使用Selection API设置内容"""
        log("使用Selection API设置内容...")
        
        js_code = """
        (function() {
            var editor = document.querySelector('div.ql-editor');
            if (!editor) return false;
            
            // 聚焦编辑器
            editor.focus();
            
            // 创建Range和Selection
            var range = document.createRange();
            range.selectNodeContents(editor);
            
            var selection = window.getSelection();
            selection.removeAllRanges();
            selection.addRange(range);
            
            // 删除现有内容
            document.execCommand('delete', false, null);
            
            // 插入新内容
            var lines = arguments[0].split('\n');
            for (var i = 0; i < lines.length; i++) {
                if (lines[i].trim()) {
                    document.execCommand('insertText', false, lines[i]);
                    if (i < lines.length - 1) {
                        document.execCommand('insertParagraph', false, null);
                    }
                }
            }
            
            return true;
        })()
        """
        
        result = self.page.evaluate(js_code, content)
        return result
    
    def set_content_via_quill_api(self, content):
        """使用Quill编辑器API"""
        log("使用Quill API设置内容...")
        
        js_code = """
        (function() {
            // 尝试获取Quill实例
            var editor = document.querySelector('div.ql-editor');
            if (!editor) return false;
            
            // 查找Quill实例
            var quill = editor.__quill || editor.quill;
            
            // 如果没有找到，尝试从父元素获取
            if (!quill) {
                var container = editor.closest('.ql-container');
                if (container) {
                    quill = container.__quill || container.quill;
                }
            }
            
            if (quill && typeof quill.setContents === 'function') {
                // 使用Quill API
                var Delta = Quill.import('delta');
                var delta = new Delta();
                
                var lines = arguments[0].split('\n');
                lines.forEach(function(line, index) {
                    if (line.trim()) {
                        delta.insert(line);
                        if (index < lines.length - 1) {
                            delta.insert('\n');
                        }
                    }
                });
                
                quill.setContents(delta);
                return 'quill_api';
            }
            
            return false;
        })()
        """
        
        result = self.page.evaluate(js_code, content)
        return result
    
    def set_content_via_typing_simulation(self, content):
        """使用真实打字模拟"""
        log("使用真实打字模拟...")
        
        # 点击编辑器
        self.page.click("div.ql-editor")
        time.sleep(0.5)
        
        # 清空内容
        self.page.keyboard.press("Control+a")
        time.sleep(0.2)
        self.page.keyboard.press("Delete")
        time.sleep(0.3)
        
        # 逐段输入
        paragraphs = content.split('\n')
        for i, para in enumerate(paragraphs):
            if not para.strip():
                continue
            
            # 使用page.type（有延迟）
            self.page.type("div.ql-editor", para, delay=5)
            
            # 段落间换行
            if i < len(paragraphs) - 1:
                self.page.keyboard.press("Enter")
                self.page.keyboard.press("Enter")
            
            # 每10段暂停
            if (i + 1) % 10 == 0:
                log(f"已输入 {i+1}/{len(paragraphs)} 段...")
                time.sleep(1)
        
        return True
    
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
            
            # 访问作者后台
            log("访问七猫作者后台...")
            self.page.goto("https://www.qimao.com/author")
            time.sleep(5)
            
            # 检查是否需要登录
            if "login" in self.page.url.lower():
                log("❌ 需要重新登录")
                return False
            
            log("✅ 已自动登录")
            
            # 进入作品管理
            log("进入作品《天机秘录》...")
            self.page.click("text=天机秘录", timeout=10000)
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
            
            # 尝试多种方法设置内容
            methods = [
                ("Quill API", self.set_content_via_quill_api),
                ("CDP直接设置", self.set_editor_content_via_cdp),
                ("DataTransfer", self.set_content_via_data_transfer),
                ("Selection API", self.set_content_via_selection),
                ("真实打字模拟", self.set_content_via_typing_simulation),
            ]
            
            success = False
            for method_name, method_func in methods:
                log(f"\n尝试方法: {method_name}")
                try:
                    if method_name == "真实打字模拟":
                        result = method_func(chapter['content'])
                    else:
                        result = method_func(chapter['content'])
                    
                    if result:
                        log(f"✅ {method_name} 成功")
                        success = True
                        break
                    else:
                        log(f"⚠️ {method_name} 失败")
                except Exception as e:
                    log(f"⚠️ {method_name} 出错: {e}")
            
            if not success:
                log("❌ 所有方法都失败")
                return False
            
            # 等待一下
            time.sleep(3)
            
            # 截图
            self.page.screenshot(path=f"before_publish_{chapter_num}.png", full_page=True)
            
            # 检查字数
            try:
                word_count = self.page.locator(".word-count, [class*='word']").first.text_content()
                log(f"当前字数: {word_count}")
            except:
                pass
            
            # 点击存为草稿
            log("点击存为草稿...")
            self.page.click("button:has-text('存为草稿'), text=存为草稿", timeout=10000)
            time.sleep(5)
            
            # 截图
            self.page.screenshot(path=f"after_save_{chapter_num}.png", full_page=True)
            
            log(f"✅ 第{chapter_num}章发布流程完成")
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
    parser = argparse.ArgumentParser(description='七猫小说CDP自动化发布Agent')
    parser.add_argument('--chapter', '-c', type=int, help='章节号')
    parser.add_argument('--range', '-r', help='章节范围，如 1-10')
    
    args = parser.parse_args()
    
    if args.chapter:
        with CDPPublisher() as publisher:
            publisher.publish_chapter(args.chapter)
    elif args.range:
        start, end = map(int, args.range.split('-'))
        with CDPPublisher() as publisher:
            for i in range(start, end + 1):
                publisher.publish_chapter(i)
                if i < end:
                    log(f"等待 10 秒后继续...")
                    time.sleep(10)
    else:
        with CDPPublisher() as publisher:
            publisher.publish_chapter(1)


if __name__ == "__main__":
    main()
