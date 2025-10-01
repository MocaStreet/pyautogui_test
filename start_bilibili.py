import webbrowser

def open_bilibili():
    """自动打开 Bilibili 官网"""
    url = "https://www.bilibili.com"
    print(f"正在打开: {url}")
    webbrowser.open(url)
    print("Bilibili 已打开")

if __name__ == "__main__":
    open_bilibili()