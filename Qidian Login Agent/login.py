#!/usr/bin/env python3
"""
起点中文网登录脚本
支持账号密码登录、验证码识别、Session保持
"""

import os
import sys
import json
import time
import pickle
from pathlib import Path
from urllib.parse import urlencode, parse_qs, urlparse

# 尝试导入必要的库
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("错误: 需要安装 playwright。请运行: pip install playwright && playwright install")
    sys.exit(1)

# 配置
QIDIAN_LOGIN_URL = "https://passport.qidian.com/"
QIDIAN_AUTHOR_URL = "https://my.qidian.com/"
COOKIE_FILE = Path(__file__).parent / ".qidian_cookies.pkl"
CONFIG_FILE = Path(__file__).parent / ".qidian_config.json"


def load_config():
    """加载配置"""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_config(config):
    """保存配置"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def load_cookies():
    """加载保存的cookies"""
    if COOKIE_FILE.exists():
        with open(COOKIE_FILE, 'rb') as f:
            return pickle.load(f)
    return None


def save_cookies(cookies):
    """保存cookies"""
    with open(COOKIE_FILE, 'wb') as f:
        pickle.dump(cookies, f)


def login_with_credentials(username, password, headless=False):
    """
    使用账号密码登录起点中文网
    
    Args:
        username: 起点账号（手机号/邮箱/用户名）
        password: 密码
        headless: 是否无头模式
    
    Returns:
        dict: 包含登录状态和cookies
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        
        page = context.new_page()
        
        try:
            # 访问登录页面
            print(f"正在访问登录页面: {QIDIAN_LOGIN_URL}")
            page.goto(QIDIAN_LOGIN_URL, wait_until='networkidle')
            
            # 等待页面加载
            time.sleep(2)
            
            # 查找账号输入框
            print("正在填写登录信息...")
            
            # 起点登录页面可能有多种形态，尝试多种选择器
            username_selectors = [
                'input[name="username"]',
                'input[name="loginname"]',
                'input[placeholder*="账号"]',
                'input[placeholder*="用户名"]',
                'input[placeholder*="手机号"]',
                'input[placeholder*="邮箱"]',
                '#username',
                '#loginname',
            ]
            
            password_selectors = [
                'input[name="password"]',
                'input[type="password"]',
                'input[placeholder*="密码"]',
                '#password',
            ]
            
            # 尝试填写用户名
            username_filled = False
            for selector in username_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).fill(username)
                        username_filled = True
                        print(f"  ✓ 已填写用户名")
                        break
                except:
                    continue
            
            if not username_filled:
                print("  ✗ 未能找到用户名输入框")
                browser.close()
                return {'success': False, 'error': '未找到用户名输入框'}
            
            # 尝试填写密码
            password_filled = False
            for selector in password_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).fill(password)
                        password_filled = True
                        print(f"  ✓ 已填写密码")
                        break
                except:
                    continue
            
            if not password_filled:
                print("  ✗ 未能找到密码输入框")
                browser.close()
                return {'success': False, 'error': '未找到密码输入框'}
            
            # 查找登录按钮
            login_button_selectors = [
                'button[type="submit"]',
                'button:has-text("登录")',
                'button:has-text("登 录")',
                'a:has-text("登录")',
                '.login-btn',
                '#login-btn',
                'input[type="submit"]',
            ]
            
            login_clicked = False
            for selector in login_button_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).click()
                        login_clicked = True
                        print(f"  ✓ 已点击登录按钮")
                        break
                except:
                    continue
            
            if not login_clicked:
                print("  ✗ 未能找到登录按钮")
                browser.close()
                return {'success': False, 'error': '未找到登录按钮'}
            
            # 等待登录结果
            print("正在等待登录结果...")
            time.sleep(3)
            
            # 检查是否登录成功
            current_url = page.url
            print(f"当前URL: {current_url}")
            
            # 检查是否有验证码
            captcha_selectors = [
                '.captcha',
                '#captcha',
                'img[alt*="验证码"]',
                'img[alt*="captcha"]',
                '.verify-code',
                '.code-img',
            ]
            
            has_captcha = False
            for selector in captcha_selectors:
                try:
                    if page.locator(selector).count() > 0 and page.locator(selector).is_visible():
                        has_captcha = True
                        print("  ! 检测到验证码，需要手动处理")
                        break
                except:
                    continue
            
            if has_captcha and headless:
                print("  ! 检测到验证码，切换到有头模式")
                browser.close()
                return login_with_credentials(username, password, headless=False)
            
            # 检查登录是否成功
            if 'passport.qidian.com' not in current_url or 'my.qidian.com' in current_url:
                # 登录成功
                cookies = context.cookies()
                save_cookies(cookies)
                
                # 获取用户信息
                user_info = {}
                try:
                    page.goto(QIDIAN_AUTHOR_URL, wait_until='networkidle')
                    time.sleep(2)
                    # 尝试提取用户信息
                    user_info['url'] = page.url
                    user_info['title'] = page.title()
                except:
                    pass
                
                browser.close()
                print("  ✓ 登录成功！")
                return {
                    'success': True,
                    'cookies': cookies,
                    'user_info': user_info
                }
            else:
                # 检查错误信息
                error_selectors = [
                    '.error-msg',
                    '.error-message',
                    '.tips-error',
                    '.login-error',
                    '[class*="error"]',
                ]
                
                error_msg = "登录失败"
                for selector in error_selectors:
                    try:
                        if page.locator(selector).count() > 0:
                            error_text = page.locator(selector).text_content()
                            if error_text:
                                error_msg = error_text.strip()
                                break
                    except:
                        continue
                
                browser.close()
                print(f"  ✗ {error_msg}")
                return {'success': False, 'error': error_msg}
                
        except PlaywrightTimeout:
            browser.close()
            print("  ✗ 登录超时")
            return {'success': False, 'error': '登录超时'}
        except Exception as e:
            browser.close()
            print(f"  ✗ 登录异常: {e}")
            return {'success': False, 'error': str(e)}


def check_login_status():
    """检查登录状态"""
    cookies = load_cookies()
    if not cookies:
        return {'logged_in': False, 'error': '未找到登录凭证'}
    
    # 使用保存的cookies访问作者后台
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        context.add_cookies(cookies)
        
        page = context.new_page()
        try:
            page.goto(QIDIAN_AUTHOR_URL, wait_until='networkidle', timeout=10000)
            time.sleep(2)
            
            current_url = page.url
            if 'my.qidian.com' in current_url or 'author.qidian.com' in current_url:
                browser.close()
                return {'logged_in': True, 'url': current_url}
            else:
                browser.close()
                return {'logged_in': False, 'error': '登录已过期', 'current_url': current_url}
        except Exception as e:
            browser.close()
            return {'logged_in': False, 'error': str(e)}


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='起点中文网登录工具')
    parser.add_argument('--username', '-u', help='起点账号')
    parser.add_argument('--password', '-p', help='密码')
    parser.add_argument('--check', '-c', action='store_true', help='检查登录状态')
    parser.add_argument('--headless', action='store_true', default=True, help='无头模式')
    parser.add_argument('--headed', action='store_true', help='有头模式（显示浏览器）')
    
    args = parser.parse_args()
    
    # 如果有headed参数，覆盖headless
    headless = not args.headed if args.headed else args.headless
    
    if args.check:
        # 检查登录状态
        result = check_login_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    
    # 获取账号密码
    username = args.username or os.getenv('QIDIAN_USERNAME')
    password = args.password or os.getenv('QIDIAN_PASSWORD')
    
    if not username or not password:
        # 尝试从配置文件中读取
        config = load_config()
        username = username or config.get('username')
        password = password or config.get('password')
    
    if not username or not password:
        print("错误: 请提供账号和密码")
        print("用法: python login.py --username 账号 --password 密码")
        print("或设置环境变量: QIDIAN_USERNAME 和 QIDIAN_PASSWORD")
        sys.exit(1)
    
    # 执行登录
    result = login_with_credentials(username, password, headless=headless)
    
    if result['success']:
        # 保存配置
        config = load_config()
        config['username'] = username
        save_config(config)
        
        print("\n登录信息:")
        print(json.dumps(result['user_info'], ensure_ascii=False, indent=2))
    else:
        print(f"\n登录失败: {result.get('error', '未知错误')}")
        sys.exit(1)


if __name__ == '__main__':
    main()
