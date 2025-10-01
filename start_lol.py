import subprocess
import cv2
import numpy as np
import pyautogui
import time
import psutil
import pygetwindow as gw

import logging

lol_window_title = "League of Legends"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s',
    handlers=[
    logging.FileHandler(r'D:\proj\pyautogui_test\lol_img\lol_script.log', 'a', encoding='utf-8'),
        logging.StreamHandler()  # 终端输出
    ]
)

def is_lol_running_by_window():
    for title in gw.getAllTitles():
        if lol_window_title in title:
            return True
    return False

def bring_lol_to_front():
    for title in gw.getAllTitles():
        if lol_window_title in title:
            win = gw.getWindowsWithTitle(title)[0]
            win.restore()
            win.activate()
            logging.info(f"已将 LOL 窗口 [{title}] 置于前端")
            return True
    return False

def find_and_click(template_path, 
                   threshold=0.9, 
                   click=True, 
                   debug=False, 
                   click_type='single',
                   wait_while_not_found=False,
                   wait_interval=1.0,
                   max_wait_time=30.0,
                   not_found_break=False):
    """
    在屏幕上查找指定图标并点击
    
    :param template_path: 图标图片路径
    :param threshold: 匹配阈值（0-1），越高越严格
    :param click: 是否执行点击
    :param debug: 是否显示调试信息
    :param click_type: 'single' 或 'double'，点击类型
    :param wait_while_not_found: 如果未找到，是否持续等待直到找到或超时
    :param wait_interval: 每次等待的间隔时间（秒）
    :param max_wait_time: 最大等待时间（秒）
    :param not_found_break: 如果未找到，是否退出程序
    :return: 返回匹配位置 (x, y)，未找到返回 None
    """
    # 1. 读取模板图片（要查找的图标）
    template = cv2.imread(template_path, cv2.IMREAD_COLOR)
    if template is None:
        logging.info(f"错误：无法加载模板图片 {template_path}")
        return None, None
    
    # 2. 截取当前屏幕
    screenshot = pyautogui.screenshot()
    screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    # 3. 使用OpenCV进行模板匹配
    result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    
    # 4. 检查匹配度是否超过阈值
    if max_val < threshold:
        logging.info(f"未找到图标，最高匹配度：{max_val:.2f} (需要 ≥ {threshold})")
        if wait_while_not_found:
            start_time = time.time()
            while time.time() - start_time < max_wait_time:
                logging.info("等待图标出现..., 共需等待 {:.1f} 秒, 已经等待 {:.1f} 秒".format(max_wait_time, time.time() - start_time))
                time.sleep(wait_interval)
                screenshot = pyautogui.screenshot()
                screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
                result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                if max_val >= threshold:
                    break
            else:
                logging.info(f"超时未找到图标，最高匹配度：{max_val:.2f} (需要 ≥ {threshold})")
                if not_found_break:
                    logging.info("设置了 not_found_break，退出程序")
                    exit(1)
                return None, None
        else:
            if not_found_break:
                logging.info("设置了 not_found_break，退出程序")
                exit(1)
            return None, None
    
    # 5. 计算图标中心位置
    h, w = template.shape[:2]
    center_x = max_loc[0] + w // 2
    center_y = max_loc[1] + h // 2
    
    if debug:
        logging.info(f"找到图标，位置：({center_x}, {center_y})，匹配度：{max_val:.2f}")
        # 绘制矩形框并显示（调试用）
        cv2.rectangle(screenshot, max_loc, (max_loc[0] + w, max_loc[1] + h), (0, 255, 0), 2)
        cv2.imshow('匹配结果', screenshot)
        cv2.waitKey(1000)  # 显示1秒
        cv2.destroyAllWindows()
    
    # 6. 直接在指定位置双击，不移动鼠标
    if click:
        if click_type == 'single':
            pyautogui.click(center_x, center_y)
        elif click_type == 'double':
            pyautogui.doubleClick(center_x, center_y)
    
    return (center_x, center_y)


def main(play_game=True):
    logging.info("开始执行脚本")
    if not is_lol_running_by_window():
        logging.info("英雄联盟未启动，准备启动")
        # 最小化所有窗口，显示桌面
        pyautogui.hotkey('win', 'd')
        subprocess.Popen(r"E:\WeGameApps\英雄联盟\WeGameLauncher\launcher.exe")
        time.sleep(0.5)  # 等待0.5秒
        start_status = False
        try_count = 0
        while not start_status:
            logging.info(f'{try_count} 次尝试查找登录按钮或启动按钮')
            x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\tgp_login_img.png", threshold=0.8, debug=True, click=False)
            if x and y:
                pyautogui.click(x, y)
            else:
                x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\tgp_start_lol_img.png", threshold=0.8, debug=True, click=False)
                if x and y:
                    pyautogui.click(x, y)
                    logging.info('找到启动按钮，点击')
                    start_status = True
            try_count += 1
            if try_count > 30:
                logging.info("尝试次数过多，退出")
                return
            time.sleep(0.5)
    else:
        logging.info("英雄联盟已启动")
        if bring_lol_to_front():
            start_status = True
        else:
            logging.info("无法将英雄联盟窗口置于前端，退出")
            return

    # 等待登录游戏界面出现
    if start_status and play_game:
        logging.info("成功启动，等待登录游戏界面并点击 play 按钮")
        x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_play_img.png", threshold=0.8, debug=True, click=True, 
                              wait_while_not_found=True, wait_interval=3.0, max_wait_time=60.0, not_found_break=True)

        logging.info("成功启动并开始匹配游戏")
        x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_playmode_img.png", threshold=0.8, debug=True, click=True, 
                              wait_while_not_found=True, wait_interval=3.0, max_wait_time=10, not_found_break=True)
        x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_douhun_img.png", threshold=0.8, debug=True, click=True, 
                              wait_while_not_found=True, wait_interval=3.0, max_wait_time=10, not_found_break=True)
        x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_playconfirm_img.png", threshold=0.8, debug=True, click=True, 
                              wait_while_not_found=True, wait_interval=3.0, max_wait_time=10, not_found_break=True)
        x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_startmatching_img.png", threshold=0.8, debug=True, click=True, 
                              wait_while_not_found=True, wait_interval=3.0, max_wait_time=10, not_found_break=True)
        
        logging.info("已经点击开始匹配，等待匹配成功")
        matched_success = False
        banhero_done = False
        start_datetime = time.time()
        while True:
            if time.time() - start_datetime > 600:
                logging.info("等待时间过长，退出")
                return

            logging.info("判断是否在匹配页面")
            x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_maching_img.png", threshold=0.8, debug=True, click=False, 
                        wait_while_not_found=False)
            if x and y:
                logging.info("检查到匹配界面，继续等待匹配")
                matched_success = False
                banhero_done = False
                time.sleep(0.5)
            else:
                logging.info("不在匹配页面，可能已经匹配成功，进入禁用或选择英雄阶段")
                matched_success = True
                time.sleep(0.5)

            if not matched_success:
                x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_acceptgame_img.png", threshold=0.8, debug=True, click=False, 
                                    wait_while_not_found=False)
                if x and y:
                    logging.info("匹配成功，点击确认")
                    pyautogui.click(x, y)
                    matched_success = True
                    continue
                logging.info("继续等待匹配成功...")
                time.sleep(3)
            
            else:                               
                logging.info("禁用和选择英雄")
                # 是否进入禁用阶段
                x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_banjue_img.png", threshold=0.8, debug=True, click=False, 
                                      wait_while_not_found=False)
                if x and y:
                    logging.info("进入禁用阶段，禁用英雄")
                    time.sleep(0.5)
                    x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_banhero_img.png", threshold=0.8, debug=True, click=False, 
                                          wait_while_not_found=False)
                    if x and y:
                        logging.info("找到禁用英雄，点击")
                        pyautogui.click(x, y)
                    else:
                        logging.info("未找到禁用英雄，不禁用")
                        x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_emptyban_img.png", threshold=0.8, debug=True, click=False,
                                                wait_while_not_found=False)
                        if x and y:
                            logging.info("找到空白禁用英雄，点击")
                            pyautogui.click(x, y)
                        else:
                            logging.info("未找到空白禁用英雄，无法禁用，可能是重新回到了匹配页面")
                            continue
                    
                    x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_confirmban_img.png", threshold=0.8, debug=True, click=True,
                                            wait_while_not_found=False)
                    if not (x and y):
                        logging.info("未找到确认禁用按钮，可能是重新回到了匹配页面")
                        continue
                    banhero_done = True
                    logging.info("禁用英雄完成，等待选择英雄")
                else:
                    logging.info("继续等待禁用阶段...")
                    time.sleep(1)
                
                if banhero_done:
                    logging.info("选择英雄")
                    time.sleep(0.5)
                    x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_startchoose_img.png", threshold=0.8, debug=True, click=False, 
                                        wait_while_not_found=False)
                    if x and y:
                        logging.info("进入选择英雄阶段，选择英雄")
                        time.sleep(0.5)
                        x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_choosehero_img.png", threshold=0.8, debug=True, click=True,
                                            wait_while_not_found=False)
                        if not (x and y):
                            logging.info("未找到英雄选择按钮，可能是重新回到了匹配页面")
                            time.sleep(0.5)
                            continue
                        time.sleep(1)
                        x, y = find_and_click(r"D:\proj\pyautogui_test\lol_img\lol_confirmchoose_img.png", threshold=0.8, debug=True, click=True,
                                            wait_while_not_found=False)
                        if not (x and y):
                            logging.info("未找到确认选择按钮，可能是重新回到了匹配页面")
                            time.sleep(0.5)
                            continue
                        logging.info("选择英雄完成，等待进入游戏")
                        break
                    continue



if __name__ == "__main__":
    main(play_game=True)