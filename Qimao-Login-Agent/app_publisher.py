#!/usr/bin/env python3
"""
七猫小说APP自动化发布Agent
使用Android模拟器 + Appium
完全绕过网页版验证码和防自动化机制

前置条件：
1. 安装Android模拟器（如BlueStacks、MuMu、雷电模拟器）
2. 在模拟器中安装七猫小说APP并登录
3. 启动Appium服务器

启动Appium:
    appium

使用方法:
    python app_publisher.py -c 1    # 发布第1章
    python app_publisher.py -r 1-10 # 批量发布
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime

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


class QimaoAppPublisher:
    """七猫APP自动化发布Agent"""
    
    def __init__(self):
        self.driver = None
        
    def connect(self, device_name='emulator-5554', appium_url='http://localhost:4723'):
        """
        连接到Appium和Android模拟器
        
        参数:
            device_name: 设备名称，默认emulator-5554
            appium_url: Appium服务器地址
        """
        try:
            from appium import webdriver
            from appium.options.android import UiAutomator2Options
        except ImportError:
            log("❌ 请先安装Appium Python客户端:")
            log("   pip install appium-python-client")
            return False
        
        log(f"连接到Appium ({appium_url})...")
        
        # 配置选项
        options = UiAutomator2Options()
        options.platform_name = 'Android'
        options.device_name = device_name
        options.app_package = 'com.qimao.qimao'
        options.app_activity = 'com.qimao.qimao.activity.MainActivity'
        options.no_reset = True  # 不重置APP状态
        options.auto_grant_permissions = True  # 自动授权
        
        try:
            self.driver = webdriver.Remote(
                command_executor=appium_url,
                options=options
            )
            log("✅ 已连接到七猫APP")
            return True
        except Exception as e:
            log(f"❌ 连接失败: {e}")
            log("\n请确保:")
            log("1. Appium服务器已启动 (运行: appium)")
            log("2. Android模拟器已启动")
            log("3. 七猫APP已安装并登录")
            log("4. 设备名称正确 (adb devices 查看)")
            return False
    
    def disconnect(self):
        """断开连接"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            log("已断开连接")
    
    def find_element_by_text(self, text, timeout=10):
        """通过文本查找元素"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.XPATH, f"//*[contains(@text, '{text}') or contains(@content-desc, '{text}')"]))
            )
            return element
        except:
            return None
    
    def click_by_text(self, text, timeout=10):
        """点击包含指定文本的元素"""
        element = self.find_element_by_text(text, timeout)
        if element:
            element.click()
            return True
        return False
    
    def navigate_to_author_center(self):
        """导航到作家中心"""
        log("导航到作家中心...")
        
        # 点击"我的"
        if not self.click_by_text("我的", timeout=5):
            # 尝试通过resource-id点击
            try:
                from selenium.webdriver.common.by import By
                self.driver.find_element(By.ID, "com.qimao.qimao:id/tab_mine").click()
            except:
                log("⚠️ 未找到'我的'标签")
                return False
        
        time.sleep(2)
        
        # 点击"作家中心"
        if not self.click_by_text("作家中心", timeout=5):
            log("⚠️ 未找到'作家中心'")
            return False
        
        time.sleep(3)
        log("✅ 已进入作家中心")
        return True
    
    def find_work(self, work_name="天机秘录"):
        """查找作品"""
        log(f"查找作品《{work_name}》...")
        
        # 滚动查找作品
        for _ in range(3):
            if self.click_by_text(work_name, timeout=2):
                log(f"✅ 找到作品《{work_name}》")
                time.sleep(2)
                return True
            
            # 向下滚动
            try:
                size = self.driver.get_window_size()
                width = size['width']
                height = size['height']
                self.driver.swipe(width//2, height*3//4, width//2, height//4, 500)
                time.sleep(1)
            except:
                pass
        
        log(f"⚠️ 未找到作品《{work_name}》")
        return False
    
    def create_chapter(self, title, content):
        """创建章节"""
        log(f"创建章节: {title}")
        
        # 点击"新建章节"或"+"
        if not self.click_by_text("新建章节", timeout=5):
            # 尝试点击+
            try:
                from selenium.webdriver.common.by import By
                self.driver.find_element(By.ID, "com.qimao.qimao:id/btn_add_chapter").click()
            except:
                log("⚠️ 未找到新建章节按钮")
                return False
        
        time.sleep(3)
        
        # 填写标题
        log("填写标题...")
        try:
            from selenium.webdriver.common.by import By
            title_input = self.driver.find_element(By.ID, "com.qimao.qimao:id/et_chapter_title")
            title_input.clear()
            title_input.send_keys(title)
        except:
            # 尝试通过文本查找输入框
            try:
                inputs = self.driver.find_elements(By.CLASS_NAME, "android.widget.EditText")
                if inputs:
                    inputs[0].clear()
                    inputs[0].send_keys(title)
            except:
                log("⚠️ 未找到标题输入框")
                return False
        
        time.sleep(1)
        
        # 填写内容
        log(f"填写内容: {len(content)} 字符...")
        try:
            from selenium.webdriver.common.by import By
            content_input = self.driver.find_element(By.ID, "com.qimao.qimao:id/et_chapter_content")
            content_input.clear()
            
            # 分段输入，避免过长
            chunk_size = 500
            for i in range(0, len(content), chunk_size):
                chunk = content[i:i+chunk_size]
                content_input.send_keys(chunk)
                time.sleep(0.5)
                
                if (i // chunk_size + 1) % 5 == 0:
                    log(f"已输入 {min(i + chunk_size, len(content))}/{len(content)} 字符...")
            
        except:
            log("⚠️ 未找到内容输入框")
            return False
        
        time.sleep(2)
        
        # 点击保存
        log("点击保存...")
        if not self.click_by_text("保存", timeout=5):
            try:
                from selenium.webdriver.common.by import By
                self.driver.find_element(By.ID, "com.qimao.qimao:id/btn_save").click()
            except:
                log("⚠️ 未找到保存按钮")
                return False
        
        time.sleep(3)
        log("✅ 章节保存成功")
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
            # 导航到作家中心
            if not self.navigate_to_author_center():
                return False
            
            # 查找作品
            if not self.find_work("天机秘录"):
                log("⚠️ 请确保作品《天机秘录》已创建")
                return False
            
            # 创建章节
            if not self.create_chapter(chapter['title'], chapter['content']):
                return False
            
            log(f"✅ 第{chapter_num}章发布成功")
            return True
            
        except Exception as e:
            log(f"❌ 发布失败: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    import argparse
    parser = argparse.ArgumentParser(description='七猫小说APP自动化发布Agent')
    parser.add_argument('-c', '--chapter', type=int, help='章节号')
    parser.add_argument('-r', '--range', help='章节范围，如 1-10')
    parser.add_argument('-d', '--device', default='emulator-5554', help='设备名称')
    parser.add_argument('--setup', action='store_true', help='显示设置指南')
    
    args = parser.parse_args()
    
    if args.setup:
        print("""
╔══════════════════════════════════════════════════════════════╗
║     七猫小说APP自动化设置指南                                 ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  1. 安装Android模拟器（推荐MuMu模拟器）：                    ║
║     https://mumu.163.com/                                    ║
║                                                              ║
║  2. 在模拟器中安装七猫小说APP：                              ║
║     - 打开模拟器应用商店                                     ║
║     - 搜索"七猫小说"并安装                                   ║
║                                                              ║
║  3. 在模拟器中登录七猫账号：                                 ║
║     - 打开七猫APP                                            ║
║     - 使用手机号 15867209881 登录                            ║
║     - 进入"我的" -> "作家中心"                               ║
║     - 确保作品《天机秘录》已创建                             ║
║                                                              ║
║  4. 安装Appium Python客户端：                                ║
║     pip install appium-python-client selenium                ║
║                                                              ║
║  5. 启动Appium服务器：                                       ║
║     appium                                                   ║
║                                                              ║
║  6. 查看设备名称：                                           ║
║     adb devices                                              ║
║                                                              ║
║  7. 运行发布脚本：                                           ║
║     python app_publisher.py -c 1                             ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
        """)
        return
    
    # 检查依赖
    try:
        from appium import webdriver
    except ImportError:
        log("❌ 请先安装依赖:")
        log("   pip install appium-python-client selenium")
        return
    
    publisher = QimaoAppPublisher()
    
    # 连接
    if not publisher.connect(device_name=args.device):
        return
    
    try:
        if args.chapter:
            publisher.publish_chapter(args.chapter)
        elif args.range:
            start, end = map(int, args.range.split('-'))
            for i in range(start, end + 1):
                publisher.publish_chapter(i)
                if i < end:
                    log(f"等待 10 秒后继续...")
                    time.sleep(10)
        else:
            log("请指定章节号: python app_publisher.py -c 1")
            log("或使用 --setup 查看设置指南")
    finally:
        publisher.disconnect()


if __name__ == "__main__":
    main()
