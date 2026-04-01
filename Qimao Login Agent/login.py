#!/usr/bin/env python3
"""
七猫小说登录脚本
支持手机号+验证码登录、手机号+密码登录、Session保持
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
QIMAO_LOGIN_URL = "https://author.qimao.com/"
QIMAO_AUTHOR_URL = "https://author.qimao.com/"
COOKIE_FILE = Path(__file__).parent / ".qimao_cookies.pkl"
CONFIG_FILE = Path(__file__).parent / ".qimao_config.json"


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


def login_with_password(phone, password, headless=False):
    """
    使用手机号+密码登录七猫小说
    
    Args:
        phone: 手机号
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
            print(f"正在访问七猫小说登录页面: {QIMAO_LOGIN_URL}")
            page.goto(QIMAO_LOGIN_URL, wait_until='networkidle')
            
            # 等待页面加载
            time.sleep(3)
            
            print("正在查找登录表单...")
            
            # 可能需要点击登录按钮打开登录框
            login_btn_selectors = [
                'text=登录',
                'text=立即登录',
                '.login-btn',
                'button:has-text("登录")',
                '.header-login',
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
            
            # 切换到密码登录
            password_tab_selectors = [
                'text=密码登录',
                'text=账号密码登录',
                '.tab:has-text("密码")',
                '[data-login-type="password"]',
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
            
            # 填写手机号
            print("正在填写登录信息...")
            phone_selectors = [
                'input[name="phone"]',
                'input[name="mobile"]',
                'input[name="username"]',
                'input[placeholder*="手机号"]',
                'input[placeholder*="账号"]',
            ]
            
            for selector in phone_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).fill(phone)
                        print("  ✓ 已填写手机号")
                        break
                except:
                    continue
            
            # 填写密码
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
            login_submit_selectors = [
                'button[type="submit"]',
                'button:has-text("登录")',
                '.submit-btn',
                '.login-submit',
            ]
            
            for selector in login_submit_selectors:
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
            print(f"当前URL: {current_url}")
            
            # 检查是否有验证码
            captcha_selectors = [
                '.captcha',
                '#captcha',
                'img[alt*="验证码"]',
                '.verify-code',
            ]
            
            has_captcha = False
            for selector in captcha_selectors:
                try:
                    if page.locator(selector).count() > 0 and page.locator(selector).is_visible():
                        has_captcha = True
                        print("  ! 检测到验证码")
                        break
                except:
                    continue
            
            if has_captcha and headless:
                print("  ! 需要处理验证码，切换到有头模式")
                browser.close()
                return login_with_password(phone, password, headless=False)
            
            # 检查是否登录成功
            if 'author.qimao.com' in current_url and 'login' not in current_url.lower():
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
                # 检查错误信息
                error_selectors = [
                    '.error-msg',
                    '.error-message',
                    '.tips-error',
                    '.login-error',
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
                print(f"\n  ✗ {error_msg}")
                return {'success': False, 'error': error_msg}
                
        except Exception as e:
            browser.close()
            print(f"  ✗ 登录异常: {e}")
            return {'success': False, 'error': str(e)}


def login_with_sms(phone, sms_code, headless=False):
    """
    使用手机号+短信验证码登录七猫小说
    
    Args:
        phone: 手机号
        sms_code: 短信验证码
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
            print(f"正在访问七猫小说登录页面: {QIMAO_LOGIN_URL}")
            page.goto(QIMAO_LOGIN_URL, wait_until='networkidle')
            
            time.sleep(3)
            
            # 可能需要点击登录按钮
            login_btn_selectors = [
                'text=登录',
                '.login-btn',
                'button:has-text("登录")',
            ]
            
            for selector in login_btn_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).click()
                        time.sleep(2)
                        break
                except:
                    continue
            
            # 切换到验证码登录
            sms_tab_selectors = [
                'text=验证码登录',
                'text=短信登录',
                '.tab:has-text("验证码")',
                '[data-login-type="sms"]',
            ]
            
            for selector in sms_tab_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).click()
                        print("  ✓ 已切换到验证码登录")
                        time.sleep(1)
                        break
                except:
                    continue
            
            # 填写手机号
            phone_selectors = [
                'input[name="phone"]',
                'input[name="mobile"]',
                'input[placeholder*="手机号"]',
            ]
            
            for selector in phone_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).fill(phone)
                        print("  ✓ 已填写手机号")
                        break
                except:
                    continue
            
            # 填写验证码
            code_selectors = [
                'input[name="code"]',
                'input[name="smsCode"]',
                'input[name="verifyCode"]',
                'input[placeholder*="验证码"]',
            ]
            
            for selector in code_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).fill(sms_code)
                        print("  ✓ 已填写验证码")
                        break
                except:
                    continue
            
            # 点击登录
            login_submit_selectors = [
                'button[type="submit"]',
                'button:has-text("登录")',
                '.submit-btn',
            ]
            
            for selector in login_submit_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.locator(selector).click()
                        print("  ✓ 已点击登录")
                        break
                except:
                    continue
            
            time.sleep(5)
            
            current_url = page.url
            if 'author.qimao.com' in current_url and 'login' not in current_url.lower():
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
            page.goto(QIMAO_AUTHOR_URL, wait_until='networkidle', timeout=10000)
            time.sleep(2)
            
            current_url = page.url
            if 'author.qimao.com' in current_url and 'login' not in current_url.lower():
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
    
    parser = argparse.ArgumentParser(description='七猫小说登录工具')
    parser.add_argument('--phone', help='手机号')
    parser.add_argument('--password', '-p', help='密码')
    parser.add_argument('--sms-code', '-s', help='短信验证码')
    parser.add_argument('--check', '-c', action='store_true', help='检查登录状态')
    parser.add_argument('--headed', action='store_true', help='有头模式')
    
    args = parser.parse_args()
    
    headless = not args.headed
    
    if args.check:
        result = check_login_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    
    phone = args.phone or os.getenv('QIMAO_PHONE')
    
    if not phone:
        config = load_config()
        phone = phone or config.get('phone')
    
    if not phone:
        print("错误: 请提供手机号")
        print("用法: python login.py --phone 手机号 --password 密码")
        print("或: python login.py --phone 手机号 --sms-code 验证码")
        sys.exit(1)
    
    if args.sms_code:
        # 验证码登录
        result = login_with_sms(phone, args.sms_code, headless=headless)
    elif args.password:
        # 密码登录
        result = login_with_password(phone, args.password, headless=headless)
    else:
        password = os.getenv('QIMAO_PASSWORD')
        if not password:
            config = load_config()
            password = config.get('password')
        
        if not password:
            print("错误: 请提供密码或短信验证码")
            sys.exit(1)
        
        result = login_with_password(phone, password, headless=headless)
    
    if result['success']:
        config = load_config()
        config['phone'] = phone
        if args.password:
            config['password'] = args.password
        save_config(config)
        
        print("\n登录信息:")
        print(json.dumps(result['user_info'], ensure_ascii=False, indent=2))
    else:
        print(f"\n登录失败: {result.get('error', '未知错误')}")
        sys.exit(1)


if __name__ == '__main__':
    main()
