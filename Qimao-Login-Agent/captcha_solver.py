#!/usr/bin/env python3
"""
七猫小说滑动验证码自动处理
使用CapMonster或手动处理
"""

import time
from playwright.sync_api import sync_playwright


def solve_slider_captcha(page):
    """
    自动处理滑动验证码
    使用模拟人类拖动的方式
    """
    print("检测到滑动验证码，正在处理...")
    
    try:
        # 查找滑块元素
        slider = page.locator(".slider-btn, .verify-slider, div[draggable='true']").first
        
        if slider.count() == 0:
            print("未找到滑块元素")
            return False
        
        # 获取滑块位置
        box = slider.bounding_box()
        if not box:
            print("无法获取滑块位置")
            return False
        
        start_x = box['x'] + box['width'] / 2
        start_y = box['y'] + box['height'] / 2
        
        print(f"滑块位置: ({start_x}, {start_y})")
        
        # 查找滑轨
        track = page.locator(".slider-track, .verify-track").first
        if track.count() > 0:
            track_box = track.bounding_box()
            end_x = track_box['x'] + track_box['width'] - 10
        else:
            # 默认拖动300像素
            end_x = start_x + 300
        
        print(f"目标位置: ({end_x}, {start_y})")
        
        # 模拟人类拖动（非线性，有加速和减速）
        page.mouse.move(start_x, start_y)
        page.mouse.down()
        
        # 分段拖动，模拟人类行为
        distance = end_x - start_x
        steps = 20
        for i in range(steps):
            # 使用缓动函数
            progress = i / steps
            ease = progress * (2 - progress)  # easeOut
            current_x = start_x + distance * ease
            
            # 添加随机偏移
            import random
            offset_y = random.uniform(-2, 2)
            
            page.mouse.move(current_x, start_y + offset_y)
            time.sleep(random.uniform(0.01, 0.05))
        
        page.mouse.move(end_x, start_y)
        page.mouse.up()
        
        print("滑块拖动完成")
        time.sleep(2)
        
        # 检查是否通过
        if "verify" not in page.url.lower() and "captcha" not in page.content().lower():
            print("✅ 验证码已通过")
            return True
        else:
            print("⚠️ 验证码可能未通过")
            return False
            
    except Exception as e:
        print(f"处理验证码失败: {e}")
        return False


def main():
    """测试验证码处理"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        print("访问七猫...")
        page.goto("https://www.qimao.com")
        time.sleep(3)
        
        # 检查是否有验证码
        if "verify" in page.content().lower() or "captcha" in page.content().lower():
            solve_slider_captcha(page)
        
        print(f"当前URL: {page.url}")
        
        browser.close()


if __name__ == "__main__":
    main()
