import ctypes
from ctypes import wintypes
import random
import pathlib
import tkinter as tk
from PIL import Image, ImageTk

KEY = '#ff00fe'                      # this colour becomes invisible

# --- the window ---
root = tk.Tk()
root.overrideredirect(True)
root.config(bg=KEY)
root.attributes('-topmost', True)
root.attributes('-transparentcolor', KEY)

folder = pathlib.Path(__file__).parent / 'frames'

# --- the part of the screen not covered by the taskbar ---
area = wintypes.RECT()
ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(area), 0)
left, right = area.left, area.right - 200
top, floor = area.top, area.bottom - 200

# --- the pictures ---
def load(name, flip=False):
    dog = Image.open(folder / f'{name}.png').convert('RGBA')
    if flip:
        dog = dog.transpose(Image.FLIP_LEFT_RIGHT)
    picture = Image.new('RGB', (200, 200), KEY)
    solid = dog.getchannel('A').point(lambda v: 255 if v > 127 else 0)
    place = ((200 - dog.width) // 2, 200 - dog.height)
    picture.paste(dog, place, mask=solid)
    return ImageTk.PhotoImage(picture)

def pictures(name, numbers, flip=False):
    return [load(f'{name}_{i}', flip) for i in numbers]

# name: (frames, milliseconds per frame, speed, seconds it lasts)
actions = {
    'idle':    (pictures('idle', [0,0,0,0,0,0,1,2,3,1]), 160,  0,   5),
    'walk':    (pictures('walk', range(6)),              130, 10,  20),
    'run':     (pictures('run', [0,1,3,4]),               90, 20,  10),
    'play':    (pictures('play', range(5)),              170,  0,  20),
    'sit':     (pictures('sit', range(4)),               350,  0, 120),
    'sleep':   (pictures('sleep', range(5)),             550,  0, 240),
    'stretch': (pictures('stretch', [0,1,2,2,2,3,0,4]),  180,  0, 1.5),
}
mirrored = {
    'walk': pictures('walk', range(6), True),
    'run':  pictures('run', [0,1,3,4], True),
}

# some jump pictures face the other way, so flip them one by one
jump_left = [load('jump_0')] + [load(f'jump_{i}', True) for i in [1,2,3]]
jump_right = [load('jump_0', True)] + [load(f'jump_{i}') for i in [1,2,3]]
actions['jump'] = (jump_left, 180, 15, 0.72)
mirrored['jump'] = jump_right

label = tk.Label(root, bg=KEY, bd=0)
label.pack()

# --- what the dog is doing now ---
x, y = left + 300, floor
direction = -1
action = 'idle'
time_left = 5000
step = 0
follow = tk.BooleanVar(value=False)

def choose(new):
    global action, time_left, step, direction
    action, step = new, 0
    time_left = actions[new][3] * 1000
    direction = random.choice([-1, 1])

def chase():
    global x, y, step
    px, py = root.winfo_pointerxy()
    side = -1 if px > x + 100 else 1               # stop beside the cursor
    tx = min(max(px + side * 120 - 100, left), right)
    ty = min(max(py - 150, top), floor)
    dx, dy = tx - x, ty - y
    distance = (dx*dx + dy*dy) ** 0.5
    if distance > 20:
        x += round(dx / distance * 20)
        y += round(dy / distance * 20)
        frames = mirrored['run'] if dx > 0 else actions['run'][0]
        label.config(image=frames[step % len(frames)])
    else:
        label.config(image=actions['sit'][0][0])   # caught up, so sit
    step += 1

# --- the loop ---
def animate():
    global x, direction, step, time_left
    if follow.get():
        chase()
        root.geometry(f'+{x}+{y}')
        root.after(90, animate)
        return
    frames, delay, speed, _ = actions[action]
    x += speed * direction
    if x <= left:
        x, direction = left, 1
    if x >= right:
        x, direction = right, -1
    if direction > 0 and action in mirrored:
        frames = mirrored[action]
    label.config(image=frames[step % len(frames)])
    root.geometry(f'+{x}+{y}')
    step += 1
    time_left -= delay
    if time_left <= 0:
        if action == 'idle':
            choose(random.choice(['walk', 'run', 'play', 'sit', 'sleep', 'stretch', 'jump']))
        else:
            choose('idle')
    root.after(delay, animate)

# --- clicking and dragging ---
moved = False

def command(name):
    global y
    follow.set(False)
    y = floor
    choose(name)

def press(event):
    global moved, grab_x, grab_y
    moved = False
    grab_x, grab_y = event.x, event.y

def drag(event):
    global x, y, moved
    if abs(event.x - grab_x) + abs(event.y - grab_y) > 5:
        moved = True
    if moved:
        follow.set(False)
        choose('idle')
        x = event.x_root - grab_x
        y = event.y_root - grab_y
        root.geometry(f'+{x}+{y}')

def release(event):
    if moved:
        command('idle')       # drop back to the floor
    else:
        command('play')

def toggle_follow():
    if not follow.get():
        command('idle')

# --- the right-click menu ---
menu = tk.Menu(root, tearoff=0)
for name in ['walk', 'run', 'play', 'sit', 'sleep', 'stretch', 'jump']:
    menu.add_command(label=name.title(), command=lambda n=name: command(n))
menu.add_checkbutton(label='Follow my mouse', variable=follow, command=toggle_follow)
menu.add_separator()
menu.add_command(label='Quit', command=root.destroy)

label.bind('<ButtonPress-1>', press)
label.bind('<B1-Motion>', drag)
label.bind('<ButtonRelease-1>', release)
label.bind('<Button-3>', lambda event: menu.tk_popup(event.x_root, event.y_root))

# --- don't take keyboard focus, and stay out of Alt+Tab ---
root.update()
user32 = ctypes.windll.user32
hwnd = user32.GetParent(root.winfo_id())
user32.SetWindowLongW(hwnd, -20, user32.GetWindowLongW(hwnd, -20) | 0x08000000 | 0x80)

animate()
root.mainloop()