#!/usr/bin/env python3
"""七猫作者后台重新登录"""

import time
import pickle
import json
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright

SKILL_DIR = Path('/app/working/workspaces/default/active_skills/Qimao-Login-Agent')
COOKIES_FILE = SKILL_DIR / '.qimao_author_cookies.pkl'
CONFIG_FILE = SKILL_DIR / '.qimao_author_config.json'

print('='*70)
print(' '*20 + '七猫作者后台重新登录')
print('='*70)

with sync_playwright() as p:
    # 启动浏览器
    print('\n启动浏览器...')
    browser = p.chromium.launch(headless=False, slow_mo=100)
    context = browser.new_context(viewport={'width': 1280, 'height': 800})
    page = context.new_page()
    
    # 访问登录页
    print('访问登录页面...')
    page.goto('https://zuozhe.qimao.com/front/register-login/login?redirect=%2Ffront%2Findex', 
              wait_until='networkidle', timeout=60000)
    time.sleep(2)
    
    # 1. 点击账号密码登录
    print('\n[1/5] 切换到账号密码登录...')
    page.click('text=账号密码登录')
    time.sleep(1)
    print('✓ 已切换')
    
    # 2. 填写手机号
    print('[2/5] 填写手机号...')
    page.fill('input[placeholder="手机号"]', '15867209881')
    print('✓ 15867209881')
    
    # 3. 填写密码
    print('[3/5] 填写密码...')
    page.fill('input[placeholder="密码"]', 'lj164599')
    print('✓ 已填写')
    
    # 4. 勾选协议
    print('[4/5] 勾选同意协议...')
    page.click('.el-checkbox')
    print('✓ 已勾选')
    time.sleep(1)
    
    # 截图
    screenshot = SKILL_DIR / f'login_ready_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
    page.screenshot(path=str(screenshot), full_page=True)
    print(f'\n截图: {screenshot}')
    
    # 5. 点击登录
    print('[5/5] 点击登录按钮...')
    page.click('.qm-btn.important.huge')
    print('✓ 已点击')
    
    # 等待登录结果
    print('\n等待登录结果...')
    time.sleep(5)
    
    # 检查状态
    current_url = page.url
    print(f'当前URL: {current_url}')
    
    if 'login' not in current_url.lower():
        print('\n' + '='*70)
        print(' '*25 + '✓ 登录成功！')
        print('='*70)
        
        # 保存cookies
        cookies = context.cookies()
        with open(COOKIES_FILE, 'wb') as f:
            pickle.dump(cookies, f)
        
        # 保存配置
        config = {
            'phone': '15867209881',
            'login_time': datetime.now().isoformat(),
            'url': current_url
        }
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        print(f'\nCookies: {len(cookies)} 个')
        print(f'已保存到: {COOKIES_FILE}')
        
        # 截图
        screenshot = SKILL_DIR / f'login_success_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
        page.screenshot(path=str(screenshot), full_page=True)
        print(f'成功截图: {screenshot}')
        
        # 保持浏览器打开
        print('\n浏览器保持打开，您可以继续操作...')
        print('按回车键关闭浏览器')
        input()
    else:
        print('\n登录可能失败')
        screenshot = SKILL_DIR / f'login_failed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
        page.screenshot(path=str(screenshot), full_page=True)
        print(f'截图: {screenshot}')
        input('按回车键关闭...')
    
    browser.close()
    print('\n✓ 完成')
