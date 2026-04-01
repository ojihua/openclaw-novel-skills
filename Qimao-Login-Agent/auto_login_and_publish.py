#!/usr/bin/env python3
"""
七猫小说自动登录和发布Agent
自动完成登录和章节发布
"""

import sys
import json
import pickle
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

# 配置
COOKIES_FILE = Path(__file__).parent / ".qimao_cookies.pkl"
CONFIG_FILE = Path(__file__).parent / ".qimao_config.json"
NOVEL_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/tianji_milu")

# 七猫小说URL
LOGIN_URL = "https://zuozhe.qimao.com/front/register-login/login"
AUTHOR_URL = "https://zuozhe.qimao.com/"


class AutoPublisher:
    """自动发布Agent"""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
    def start(self, headed=True):
        """启动浏览器"""
        print("启动浏览器...")
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=not headed)
        self.context = self.browser.new_context(
            viewport={'width': 1280, 'height': 800}
        )
        self.page = self.context.new_page()
        print("✓ 浏览器已启动")
        
    def login(self, phone="15867209881", password="lj164599"):
        """自动登录"""
        print(f"\n正在登录: {phone}")
        
        # 访问登录页面
        self.page.goto(LOGIN_URL, wait_until='networkidle')
        time.sleep(2)
        
        # 查找手机号输入框
        try:
            phone_input = self.page.query_selector('input[type="tel"], input[placeholder*="手机号"], input[name="mobile"]')
            if phone_input:
                phone_input.fill(phone)
                print("✓ 填写手机号")
            
            # 查找密码输入框
            password_input = self.page.query_selector('input[type="password"], input[placeholder*="密码"]')
            if password_input:
                password_input.fill(password)
                print("✓ 填写密码")
            
            # 查找登录按钮
            login_btn = self.page.query_selector('button:has-text("登录"), button[type="submit"]')
            if login_btn:
                login_btn.click()
                print("✓ 点击登录按钮")
            
            time.sleep(3)
            
            # 检查是否登录成功
            if 'login' not in self.page.url:
                print("✓ 登录成功")
                return True
            else:
                print("⚠ 可能需要验证码")
                return False
                
        except Exception as e:
            print(f"登录出错: {e}")
            return False
    
    def save_cookies(self):
        """保存cookies"""
        cookies = self.context.cookies()
        with open(COOKIES_FILE, 'wb') as f:
            pickle.dump(cookies, f)
        print(f"✓ 已保存 {len(cookies)} 个cookies")
    
    def navigate_to_works(self):
        """导航到作品管理页面"""
        print("\n导航到作品管理页面...")
        self.page.goto(AUTHOR_URL, wait_until='networkidle')
        time.sleep(2)
        print(f"当前页面: {self.page.url}")
        
    def find_novel(self, novel_name="天机秘录"):
        """查找小说"""
        print(f"\n查找小说: {novel_name}")
        
        # 等待页面加载
        self.page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # 获取页面内容
        content = self.page.content()
        
        if novel_name in content:
            print(f"✓ 找到小说: {novel_name}")
            return True
        else:
            print("⚠ 未找到小说，可能需要手动查找")
            return False
    
    def get_chapters(self):
        """获取章节列表"""
        chapters = []
        for i in range(1, 147):  # 1-146章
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
                    'content': content
                })
        
        return chapters
    
    def run(self):
        """运行发布流程"""
        print("="*70)
        print(" "*20 + "七猫小说自动发布Agent")
        print("="*70)
        
        # 启动浏览器
        self.start(headed=True)
        
        # 尝试登录
        if not self.login():
            print("\n⚠ 自动登录失败，请手动完成登录")
            print("请在浏览器中完成登录和验证码")
            time.sleep(30)  # 等待30秒让用户完成登录
        
        # 保存cookies
        self.save_cookies()
        
        # 导航到作品管理
        self.navigate_to_works()
        
        # 查找小说
        self.find_novel()
        
        # 获取章节
        chapters = self.get_chapters()
        print(f"\n准备发布 {len(chapters)} 章")
        
        # 显示章节信息
        print("\n章节信息:")
        for ch in chapters[:5]:
            print(f"  第{ch['number']:03d}章: {ch['title'][:30]}")
        if len(chapters) > 10:
            print(f"  ... 还有 {len(chapters)-10} 章 ...")
        for ch in chapters[-5:]:
            print(f"  第{ch['number']:03d}章: {ch['title'][:30]}")
        
        print("\n" + "="*70)
        print("浏览器已打开，请手动操作完成发布")
        print("="*70)
        print("\n操作步骤:")
        print("1. 在浏览器中找到《天机秘录》")
        print("2. 点击进入作品管理")
        print("3. 点击'新建章节'")
        print("4. 从以下目录复制章节内容:")
        print(f"   {NOVEL_DIR}")
        print("5. 粘贴并发布")
        print("="*70)
        
        # 保持浏览器打开
        print("\n浏览器将保持打开状态...")
        print("请手动完成发布操作")
        print("完成后关闭浏览器即可")
        
        # 无限循环保持浏览器打开
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        
        # 关闭浏览器
        self.browser.close()
        self.playwright.stop()
        print("\n✓ 浏览器已关闭")


def main():
    publisher = AutoPublisher()
    publisher.run()


if __name__ == '__main__':
    main()
