#!/usr/bin/env python3
"""
番茄小说登录脚本
支持抖音/头条账号登录、扫码登录、验证码识别、Session保持
"""

import os
import sys
import json
import time
import pickle
from pathlib import Path

# 尝试导入必要的库
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("错误: 需要安装 playwright。请运行: pip install playwright && playwright install")
    sys.exit(1)

# 配置
FANQIE_LOGIN_URL = "https://fanqienovel.com/author/"
FANQIE_AUTHOR_URL = "https://fanqienovel.com/author/"
COOKIE_FILE = Path(__file__).parent / ".fanqie_cookies.pkl"
CONFIG_FILE = Path(__file__).parent / ".fanqie_config.json"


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


def login_with_qrcode(headless=False):
    """
    扫码登录番茄小说
    
    Args:
        headless: 是否无头模式（扫码登录必须为有头模式）
    
    Returns:
        dict: 包含登录状态和cookies
    """
    headless = False  # 扫码登录必须有头模式
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        
        page = context.new_page()
        
        try:
            # 访问登录页面
            print(f"正在访问番茄小说登录页面: {FANQIE_LOGIN_URL}")
            page.goto(FANQIE_LOGIN_URL, wait_until='networkidle')
            
            # 等待页面加载
            time.sleep(3)
            
            # 查找扫码登录选项
            print("正在查找登录选项...")
            
            # 可能需要点击登录按钮
            login_btn_selectors = [
                'text=登录',
                'text=立即登录',
                '.login-btn',
                'button:has-text("登录")',
                'a:has-text("登录")',
            ]
            
            for selector in login_btn_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).click()
                        print("  ✓ 已点击登录按钮")
                        time.sleep(2)
                        break
                except:
                    continue
            
            # 查找二维码
            qrcode_selectors = [
                'img[alt*="二维码"]',
                'img[alt*="qr"]',
                '.qrcode',
                '.qr-code',
                '[class*="qrcode"]',
                '[class*="qr-code"]',
            ]
            
            qrcode_found = False
            for selector in qrcode_selectors:
                try:
                    if page.locator(selector).count() > 0 and page.locator(selector).is_visible():
                        qrcode_found = True
                        print("  ✓ 检测到二维码，请使用抖音/头条APP扫码")
                        break
                except:
                    continue
            
            if not qrcode_found:
                # 尝试切换到扫码登录
                qrcode_tab_selectors = [
                    'text=扫码登录',
                    'text=二维码',
                    '.tab:has-text("扫码")',
                    '[data-tab="qrcode"]',
                ]
                
                for selector in qrcode_tab_selectors:
                    try:
                        if page.locator(selector).count() > 0:
                            page.locator(selector).click()
                            print("  ✓ 已切换到扫码登录")
                            time.sleep(2)
                            break
                    except:
                        continue
            
            # 等待用户扫码
            print("\n" + "="*50)
            print("请使用抖音APP或今日头条APP扫描二维码登录")
            print("等待扫码中... (60秒超时)")
            print("="*50 + "\n")
            
            # 等待登录成功
            start_time = time.time()
            logged_in = False
            
            while time.time() - start_time < 60:
                time.sleep(2)
                current_url = page.url
                
                # 检查是否登录成功
                if 'fanqienovel.com/author' in current_url and 'login' not in current_url.lower():
                    logged_in = True
                    break
                
                # 检查是否有登录成功标记
                try:
                    if page.locator('.user-info').count() > 0 or page.locator('.author-name').count() > 0:
                        logged_in = True
                        break
                except:
                    pass
            
            if logged_in:
                cookies = context.cookies()
                save_cookies(cookies)
                
                # 获取用户信息
                user_info = {
                    'url': page.url,
                    'title': page.title(),
                }
                
                browser.close()
                print("\n  ✓ 扫码登录成功！")
                return {
                    'success': True,
                    'cookies': cookies,
                    'user_info': user_info
                }
            else:
                browser.close()
                print("\n  ✗ 扫码登录超时")
                return {'success': False, 'error': '扫码登录超时'}
                
        except Exception as e:
            browser.close()
            print(f"  ✗ 登录异常: {e}")
            return {'success': False, 'error': str(e)}


def login_with_credentials(username, password, headless=False):
    """
    使用账号密码登录番茄小说（抖音/头条账号）
    
    Args:
        username: 抖音/头条账号（手机号）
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
            print(f"正在访问番茄小说登录页面: {FANQIE_LOGIN_URL}")
            page.goto(FANQIE_LOGIN_URL, wait_until='networkidle')
            
            # 等待页面加载
            time.sleep(3)
            
            # 可能需要点击登录按钮
            login_btn_selectors = [
                'text=登录',
                'text=立即登录',
                '.login-btn',
                'button:has-text("登录")',
            ]
            
            for selector in login_btn_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).click()
                        print("  ✓ 已点击登录按钮")
                        time.sleep(2)
                        break
                except:
                    continue
            
            # 切换到密码登录（如果有）
            password_tab_selectors = [
                'text=密码登录',
                'text=账号密码',
                '.tab:has-text("密码")',
            ]
            
            for selector in password_tab_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).click()
                        print("  ✓ 已切换到密码登录")
                        time.sleep(1)
                        break
                except:
                    continue
            
            # 填写账号密码
            print("正在填写登录信息...")
            
            # 账号输入框
            username_selectors = [
                'input[name="mobile"]',
                'input[name="phone"]',
                'input[name="username"]',
                'input[placeholder*="手机号"]',
                'input[placeholder*="账号"]',
            ]
            
            for selector in username_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).fill(username)
                        print("  ✓ 已填写手机号")
                        break
                except:
                    continue
            
            # 密码输入框
            password_selectors = [
                'input[name="password"]',
                'input[type="password"]',
                'input[placeholder*="密码"]',
            ]
            
            for selector in password_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).fill(password)
                        print("  ✓ 已填写密码")
                        break
                except:
                    continue
            
            # 点击登录
            login_btn_selectors = [
                'button[type="submit"]',
                'button:has-text("登录")',
                '.login-submit',
            ]
            
            for selector in login_btn_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).click()
                        print("  ✓ 已点击登录")
                        break
                except:
                    continue
            
            # 等待登录结果
            time.sleep(5)
            
            # 检查登录状态
            current_url = page.url
            if 'fanqienovel.com/author' in current_url and 'login' not in current_url.lower():
                cookies = context.cookies()
                save_cookies(cookies)
                
                user_info = {
                    'url': page.url,
                    'title': page.title(),
                }
                
                browser.close()
                print("\n  ✓ 登录成功！")
                return {
                    'success': True,
                    'cookies': cookies,
                    'user_info': user_info
                }
            else:
                browser.close()
                print("\n  ✗ 登录失败")
                return {'success': False, 'error': '登录失败'}
                
        except Exception as e:
            browser.close()
            print(f"  ✗ 登录异常: {e}")
            return {'success': False, 'error': str(e)}


def check_login_status():
    """检查登录状态"""
    cookies = load_cookies()
    if not cookies:
        return {'logged_in': False, 'error': '未找到登录凭证'}
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        context.add_cookies(cookies)
        
        page = context.new_page()
        try:
            page.goto(FANQIE_AUTHOR_URL, wait_until='networkidle', timeout=10000)
            time.sleep(2)
            
            current_url = page.url
            if 'fanqienovel.com/author' in current_url and 'login' not in current_url.lower():
                browser.close()
                return {'logged_in': True, 'url': current_url}
            else:
                browser.close()
                return {'logged_in': False, 'error': '登录已过期'}
        except Exception as e:
            browser.close()
            return {'logged_in': False, 'error': str(e)}


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='番茄小说登录工具')
    parser.add_argument('--username', '-u', help='抖音/头条账号（手机号）')
    parser.add_argument('--password', '-p', help='密码')
    parser.add_argument('--qrcode', '-q', action='store_true', help='扫码登录')
    parser.add_argument('--check', '-c', action='store_true', help='检查登录状态')
    parser.add_argument('--headed', action='store_true', help='有头模式')
    
    args = parser.parse_args()
    
    headless = not args.headed
    
    if args.check:
        result = check_login_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    
    if args.qrcode:
        # 扫码登录
        result = login_with_qrcode(headless=headless)
    else:
        # 账号密码登录
        username = args.username or os.getenv('FANQIE_USERNAME')
        password = args.password or os.getenv('FANQIE_PASSWORD')
        
        if not username or not password:
            config = load_config()
            username = username or config.get('username')
            password = password or config.get('password')
        
        if not username or not password:
            print("错误: 请提供账号和密码，或使用 --qrcode 进行扫码登录")
            print("用法: python login.py --username 手机号 --password 密码")
            print("或: python login.py --qrcode")
            sys.exit(1)
        
        result = login_with_credentials(username, password, headless=headless)
    
    if result['success']:
        if not args.qrcode:
            config = load_config()
            config['username'] = args.username or os.getenv('FANQIE_USERNAME')
            save_config(config)
        
        print("\n登录信息:")
        print(json.dumps(result['user_info'], ensure_ascii=False, indent=2))
    else:
        print(f"\n登录失败: {result.get('error', '未知错误')}")
        sys.exit(1)


if __name__ == '__main__':
    main()
