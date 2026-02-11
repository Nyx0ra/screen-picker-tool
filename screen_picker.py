import mss
import cv2
import numpy as np
import time
import argparse
import sys

class ScreenPicker:
    """
    通用屏幕选区工具类
    用于交互式地获取屏幕特定区域的坐标信息
    """

    def __init__(self):
        self.sct = mss.mss()

    def capture_screen(self, monitor_index: int = 1) -> np.ndarray:
        """
        捕获指定显示器的截图
        :param monitor_index: 显示器索引，1 为主屏幕
        :return: OpenCV 格式的图像数组
        """
        # 获取显示器配置
        monitor = self.sct.monitors[monitor_index]
        # 截屏
        screenshot = self.sct.grab(monitor)
        # 转换为 numpy 数组并处理颜色通道 (BGRA -> BGR)
        img = np.array(screenshot)
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

    def pick_area(self, delay: int = 3) -> dict:
        """
        执行选区逻辑
        :param delay: 执行前的等待秒数
        :return: 包含坐标信息的字典
        """
        print(f">>> 请在 {delay} 秒内切换到目标画面...")
        time.sleep(delay)

        # 截图
        img = self.capture_screen()
        
        # 定义窗口名称
        window_name = "Selector - Press ENTER or SPACE to confirm, 'c' to cancel"
        
        # 弹出 OpenCV ROI 选择器
        # showCrosshair=True: 显示十字准星
        # fromCenter=False: 从左上角开始拖动而非中心
        roi = cv2.selectROI(window_name, img, showCrosshair=True, fromCenter=False)
        
        # 释放窗口资源
        cv2.destroyAllWindows()
        
        x, y, w, h = roi

        if w == 0 or h == 0:
            print(">>> [错误]: 未选择任何有效区域。")
            return None
        
        coords = {
            "top": int(y),
            "left": int(x),
            "width": int(w),
            "height": int(h)
        }
        
        return coords

def main():
    # 命令行参数解析
    parser = argparse.ArgumentParser(description="Screen Picker - 交互式屏幕选区坐标获取工具")
    parser.add_argument(
        "-d", "--delay", 
        type=int, 
        default=3, 
        help="截图前的延迟时间 (秒)，默认为 3 秒"
    )
    args = parser.parse_args()

    # 实例化并运行
    picker = ScreenPicker()
    result = picker.pick_area(delay=args.delay)

    if result:
        print("\n" + "="*30)
        print("选区坐标 (JSON 格式):")
        print(result)
        print("="*30)
        print(f"\n代码调用参考:\nregion = ({result['left']}, {result['top']}, {result['width']}, {result['height']})")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n>>> 用户取消操作。")
        sys.exit(0)