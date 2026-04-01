#!/usr/bin/env python3
"""
七猫小说验证码解决方案
使用更智能的方式处理滑动验证码
"""

import os
import sys
import time
import pickle
import logging
from pathlib import Path
from datetime import datetime

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
COOKIES_FILE = SKILL_DIR / ".qimao_cookies.pkl"
LOGS_DIR = SKILL_DIR / "logs"
LOG_FILE = LOGS_DIR / "captcha_solver.log"

# 确保日志目录存在
LOGS_DIR.mkdir(exist_ok=True)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('CaptchaSolver')


def solve_slide_captcha_v2(page):
    """
    改进的滑动验证码解决方案
    """
    logger.info("开始解决滑动验证码...")
    
    try:
        # 等待滑块出现
        page.wait_for_selector('.slider, .slide-btn, [class*="slider"]', timeout=10000)
        
        # 获取滑块和滑轨
        slider = page.locator('.slider, .slide-btn, [class*="slider"]').first
        
        # 获取滑块位置
        slider_box = slider.bounding_box()
        if not slider_box:
            logger.error("无法获取滑块位置")
            return False
        
        logger.info(f"滑块位置: x={slider_box['x']}, y={slider_box['y']}, width={slider_box['width']}")
        
        # 获取滑轨（背景条）
        track = page.locator('.slide-track, .track, [class*="track"]').first
        if track:
            track_box = track.bounding_box()
            if track_box:
                logger.info(f"滑轨位置: x={track_box['x']}, width={track_box['width']}")
                # 计算滑动距离
                slide_distance = track_box['width'] - slider_box['width'] - 10
            else:
                slide_distance = 280  # 默认值
        else:
            slide_distance = 280  # 默认值
        
        logger.info(f"滑动距离: {slide_distance}px")
        
        # 获取起始位置
        start_x = slider_box['x'] + slider_box['width'] / 2
        start_y = slider_box['y'] + slider_box['height'] / 2
        
        # 移动到起始位置
        page.mouse.move(start_x, start_y)
        time.sleep(0.5)
        
        # 按下鼠标
        page.mouse.down()
        time.sleep(0.3)
        
        # 分段滑动，模拟人类行为
        # 使用贝塞尔曲线模拟更自然的滑动
        steps = 30
        for i in range(steps):
            # 计算进度
            progress = (i + 1) / steps
            
            # 添加非线性加速
            if progress < 0.3:
                # 加速阶段
                ease = progress * progress * 3
            elif progress < 0.7:
                # 匀速阶段
                ease = 0.27 + (progress - 0.3) * 1.15
            else:
                # 减速阶段
                remaining = 1 - progress
                ease = 1 - remaining * remaining * 3
            
            # 计算当前位置
            current_distance = slide_distance * ease
            
            # 添加随机抖动
            jitter_x = (i % 5 - 2) * 1.5
            jitter_y = (i % 3 - 1) * 0.5
            
            # 移动鼠标
            page.mouse.move(
                start_x + current_distance + jitter_x,
                start_y + jitter_y
            )
            
            # 随机延迟
            delay = 0.02 + (i % 3) * 0.01
            time.sleep(delay)
        
        # 释放鼠标
        time.sleep(0.2)
        page.mouse.up()
        
        logger.info("滑动完成")
        
        # 等待验证结果
        time.sleep(3)
        
        # 检查是否验证成功
        current_url = page.url
        page_content = page.content().lower()
        
        if 'verify' not in page_content and 'captcha' not in page_content:
            logger.info("✓ 验证成功")
            return True
        else:
            logger.warning("验证可能失败，页面仍有验证元素")
            return False
            
    except Exception as e:
        logger.error(f"解决验证码失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def manual_solve_captcha(page):
    """
    手动解决验证码（当自动解决失败时使用）
    """
    print("\n" + "="*70)
    print(" "*25 + "验证码验证")
    print("="*70)
    print("\n请完成滑动验证码：")
    print("1. 在浏览器中拖动橙色滑块到最右侧")
    print("2. 等待页面自动跳转")
    print("\n完成后按回车键继续...")
    print("="*70)
    
    input()
    
    # 等待页面加载
    time.sleep(3)
    
    # 检查当前状态
    current_url = page.url
    page_content = page.content().lower()
    
    print(f"\n当前URL: {current_url}")
    
    if 'verify' not in page_content and 'captcha' not in page_content:
        print("✓ 验证成功")
        return True
    else:
        print("⚠️ 验证可能未完成")
        return False


def open_author_platform_with_captcha():
    """打开作者平台并处理验证码"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("未安装playwright，请运行: pip install playwright")
        return False
    
    # 加载cookies
    cookies = []
    if COOKIES_FILE.exists():
        try:
            with open(COOKIES_FILE, 'rb') as f:
                cookies = pickle.load(f)
            logger.info(f"已加载 {len(cookies)} 个cookies")
        except Exception as e:
            logger.error(f"加载cookies失败: {e}")
    
    print("\n" + "="*70)
    print(" "*20 + "七猫小说作者平台")
    print("="*70)
    
    try:
        with sync_playwright() as p:
            # 启动浏览器
            browser = p.chromium.launch(
                headless=False,
                slow_mo=50,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process',
                ]
            )
            
            # 创建上下文
            context = browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            
            # 添加cookies
            if cookies:
                playwright_cookies = []
                for cookie in cookies:
                    pc = {
                        'name': cookie['name'],
                        'value': cookie['value'],
                        'domain': cookie.get('domain', '.qimao.com'),
                        'path': cookie.get('path', '/'),
                    }
                    if 'expires' in cookie and cookie['expires']:
                        pc['expires'] = cookie['expires']
                    playwright_cookies.append(pc)
                context.add_cookies(playwright_cookies)
            
            page = context.new_page()
            
            # 访问作者平台
            url = "https://www.qimao.com/author/"
            print(f"\n正在访问: {url}")
            
            page.goto(url, wait_until='networkidle', timeout=60000)
            time.sleep(3)
            
            # 检查是否需要验证
            page_content = page.content().lower()
            
            if 'verify' in page_content or 'captcha' in page_content or 'slide' in page_content:
                print("\n⚠️ 检测到验证码")
                
                # 截图
                screenshot_path = SKILL_DIR / f"captcha_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"验证码截图: {screenshot_path}")
                
                # 尝试自动解决
                if solve_slide_captcha_v2(page):
                    print("✓ 自动验证成功")
                else:
                    print("⚠️ 自动验证失败，切换到手动模式")
                    manual_solve_captcha(page)
            
            # 获取当前状态
            current_url = page.url
            title = page.title()
            
            print(f"\n当前URL: {current_url}")
            print(f"页面标题: {title}")
            
            # 截图
            screenshot_path = SKILL_DIR / f"author_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            page.screenshot(path=str(screenshot_path), full_page=True)
            print(f"页面截图: {screenshot_path}")
            
            # 查找小说
            print("\n正在查找小说列表...")
            
            # 尝试多种选择器
            selectors = [
                '.book-item',
                '.novel-item',
                '.work-item',
                '.book-card',
                '[class*="book"]',
                '[class*="novel"]',
            ]
            
            novels = []
            for selector in selectors:
                try:
                    elements = page.locator(selector).all()
                    if elements:
                        print(f"找到 {len(elements)} 个元素")
                        for elem in elements[:10]:  # 最多10个
                            try:
                                text = elem.inner_text(timeout=1000)
                                if text and len(text) < 100:
                                    novels.append(text.strip())
                            except:
                                pass
                        break
                except:
                    continue
            
            if novels:
                print(f"\n✓ 找到 {len(novels)} 本小说:")
                for i, novel in enumerate(novels, 1):
                    print(f"{i}. {novel[:50]}")
            else:
                print("\n未找到小说列表")
            
            # 交互式菜单
            print("\n" + "="*70)
            print("操作选项:")
            print("1. 刷新页面")
            print("2. 截图保存")
            print("3. 退出")
            print("="*70)
            
            while True:
                choice = input("\n请选择操作: ").strip()
                
                if choice == '1':
                    page.reload()
                    time.sleep(3)
                    print("页面已刷新")
                elif choice == '2':
                    screenshot_path = SKILL_DIR / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    page.screenshot(path=str(screenshot_path), full_page=True)
                    print(f"截图已保存: {screenshot_path}")
                elif choice == '3':
                    break
            
            # 保存cookies
            new_cookies = context.cookies()
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(new_cookies, f)
            logger.info(f"已保存 {len(new_cookies)} 个cookies")
            
            browser.close()
            return True
            
    except Exception as e:
        logger.error(f"运行失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("\n" + "="*70)
    print(" "*20 + "七猫小说验证码解决方案")
    print("="*70)
    print("\n此工具将：")
    print("1. 使用已保存的cookies登录")
    print("2. 自动尝试解决滑动验证码")
    print("3. 打开作者平台并查找小说")
    print("="*70)
    
    input("\n按回车键开始...")
    
    success = open_author_platform_with_captcha()
    
    if success:
        print("\n✓ 操作完成")
    else:
        print("\n✗ 操作失败")
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
