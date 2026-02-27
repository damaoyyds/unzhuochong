import tkinter as tk
import random
import time
import os
from pystray import Icon, Menu, MenuItem
from PIL import Image

class DesktopPet:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-transparentcolor', 'white')
        
        self.canvas = tk.Canvas(self.root, width=100, height=100, bg='white', highlightthickness=0)
        self.canvas.pack()
        
        self.image_paths = ['images/un1.png', 'images/un2.png']
        self.images = []
        for path in self.image_paths:
            if os.path.exists(path):
                try:
                    img = tk.PhotoImage(file=path)
                    self.images.append(img)
                except Exception as e:
                    print(f"加载图片 {path} 失败: {e}")
        
        if not self.images:
            print("没有可用的图片，创建默认图像")
            default_img = tk.PhotoImage(width=100, height=100)
            self.images.append(default_img)
        
        self.current_image = 0
        self.image = self.canvas.create_image(50, 50, image=self.images[self.current_image])
        
        self.dragging = False
        self.offset_x = 0
        self.offset_y = 0
        
        self.canvas.bind('<Button-1>', self.on_left_click)
        self.canvas.bind('<Button-3>', self.on_right_click)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        
        self.speed = 2
        self.direction = [random.choice([-1, 1]), random.choice([-1, 1])]
        self.move_timer = 0
        self.animation_timer = 0
        self.sleep_timer = 0
        self.is_sleeping = False
        self.is_hidden = False
        
        self.setup_system_tray()
        self.update()
    
    def setup_system_tray(self):
        icon_path = 'images/icon.png'
        if os.path.exists(icon_path):
            try:
                image = Image.open(icon_path)
                menu = Menu(
                    MenuItem('显示', self.show_pet),
                    MenuItem('隐藏', self.hide_pet),
                    MenuItem('退出', self.quit_app)
                )
                self.tray_icon = Icon('Desktop Pet', image, '桌面宠物', menu)
                import threading
                threading.Thread(target=self.tray_icon.run, daemon=True).start()
            except Exception as e:
                print(f"创建系统托盘失败: {e}")
        else:
            print(f"图标文件 {icon_path} 不存在")
    
    def show_pet(self):
        self.is_hidden = False
        self.root.deiconify()
    
    def hide_pet(self):
        self.is_hidden = True
        self.root.withdraw()
    
    def quit_app(self):
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
        self.root.quit()
    
    def on_left_click(self, event):
        self.dragging = True
        self.offset_x = event.x
        self.offset_y = event.y
        self.is_sleeping = False
        self.sleep_timer = time.time()
    
    def on_right_click(self, event):
        self.show_context_menu(event)
    
    def show_context_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="显示/隐藏", command=self.toggle_visibility)
        menu.add_command(label="退出", command=self.quit_app)
        menu.post(event.x_root, event.y_root)
    
    def toggle_visibility(self):
        if self.is_hidden:
            self.show_pet()
        else:
            self.hide_pet()
    
    def on_drag(self, event):
        if self.dragging:
            x = self.root.winfo_x() + (event.x - self.offset_x)
            y = self.root.winfo_y() + (event.y - self.offset_y)
            self.root.geometry(f"100x100+{x}+{y}")
    
    def update(self):
        if not self.is_hidden:
            current_time = time.time()
            
            # 睡眠模式
            if not self.is_sleeping and current_time - self.sleep_timer > 30:
                self.is_sleeping = True
                self.speed = 0.5
            elif self.is_sleeping and current_time - self.sleep_timer < 30:
                self.is_sleeping = False
                self.speed = 2
            
            # 动画效果
            if current_time - self.animation_timer > 0.5:
                self.current_image = (self.current_image + 1) % len(self.images)
                self.canvas.itemconfig(self.image, image=self.images[self.current_image])
                self.animation_timer = current_time
            
            # 随机移动
            if current_time - self.move_timer > 1:
                self.direction = [random.choice([-1, 1]), random.choice([-1, 1])]
                self.move_timer = current_time
            
            x = self.root.winfo_x() + int(self.direction[0] * self.speed)
            y = self.root.winfo_y() + int(self.direction[1] * self.speed)
            
            # 边界检测
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            
            if x < 0 or x > screen_width - 100:
                self.direction[0] *= -1
            if y < 0 or y > screen_height - 100:
                self.direction[1] *= -1
            
            self.root.geometry(f"100x100+{x}+{y}")
        
        self.root.after(50, self.update)

if __name__ == "__main__":
    root = tk.Tk()
    pet = DesktopPet(root)
    root.mainloop()