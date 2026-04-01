#!/usr/bin/env python3
"""
七猫滑动验证码自动识别和拖动
使用OpenCV识别滑块位置
"""

import cv2
import numpy as np
from PIL import Image
import io


def find_slider_position(screenshot_bytes):
    """
    从截图中找到滑块的位置
    返回: (x, y, width, height)
    """
    # 加载图片
    image = cv2.imdecode(np.frombuffer(screenshot_bytes, np.uint8), cv2.IMREAD_COLOR)
    
    # 转换为灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # 查找橙色/红色滑块（七猫滑块是橙色的）
    # 转换到HSV色彩空间
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    
    # 定义橙色范围
    lower_orange = np.array([10, 100, 100])
    upper_orange = np.array([25, 255, 255])
    
    # 创建掩码
    mask = cv2.inRange(hsv, lower_orange, upper_orange)
    
    # 查找轮廓
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # 找到最大的矩形轮廓（滑块）
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        # 滑块通常是正方形或接近正方形
        if 30 < w < 80 and 30 < h < 80:
            return (x, y, w, h)
    
    return None


def find_track_end(screenshot_bytes, slider_x):
    """
    找到滑轨的终点位置
    """
    image = cv2.imdecode(np.frombuffer(screenshot_bytes, np.uint8), cv2.IMREAD_COLOR)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # 查找滑轨（灰色条）
    # 在滑块右侧查找灰色区域
    height, width = gray.shape
    
    # 滑轨通常在滑块右侧
    for x in range(slider_x + 50, width - 10):
        # 检查这一列是否是灰色滑轨
        column = gray[:, x]
        # 滑轨区域应该是连续的灰色
        if np.mean(column) > 200:  # 较亮的区域
            return x
    
    return slider_x + 280  # 默认距离


def solve_captcha(page):
    """
    自动解决滑动验证码
    """
    print("正在识别滑动验证码...")
    
    # 截图
    screenshot = page.screenshot()
    
    # 查找滑块位置
    slider_pos = find_slider_position(screenshot)
    if not slider_pos:
        print("未找到滑块")
        return False
    
    x, y, w, h = slider_pos
    print(f"滑块位置: ({x}, {y}, {w}, {h})")
    
    # 查找滑轨终点
    end_x = find_track_end(screenshot, x)
    print(f"目标位置: {end_x}")
    
    # 计算拖动距离
    distance = end_x - x - w // 2
    print(f"拖动距离: {distance}")
    
    # 执行拖动
    start_x = x + w // 2
    start_y = y + h // 2
    
    page.mouse.move(start_x, start_y)
    page.mouse.down()
    
    # 分段拖动，模拟人类
    import random
    steps = 20
    for i in range(steps):
        progress = i / steps
        # 使用缓动函数
        ease = progress * (2 - progress)
        current_x = start_x + distance * ease
        offset_y = random.uniform(-2, 2)
        page.mouse.move(current_x, start_y + offset_y)
        page.wait_for_timeout(random.randint(10, 30))
    
    page.mouse.move(start_x + distance, start_y)
    page.mouse.up()
    
    print("滑块拖动完成")
    return True


if __name__ == "__main__":
    # 测试
    print("滑动验证码识别模块")
