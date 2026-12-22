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
    'idle':  (pictures('idle', [0,0,0,0,0,0,1,2,3,1]), 160,  0,   5),
    'walk':  (pictures('walk', range(6)),              130, 10,  20),
    'run':   (pictures('run', [0,1,3,4]),               90, 20,  10),
    'play':  (pictures('play', range(5)),              170,  0,  20),
    'sit':   (pictures('sit', range(4)),               350,  0, 120),
    'sleep': (pictures('sleep', range(5)),             550,  0, 240),
}
mirrored = {
    'walk': pictures('walk', range(6), True),
    'run':  pictures('run', [0,1,3,4], True),
}

label = tk.Label(root, bg=KEY, bd=0)
label.pack()

# --- what the dog is doing now ---
x = 300
y = root.winfo_screenheight() - 200
direction = -1
action = 'idle'
time_left = 5000
step = 0

def choose(new):
    global action, time_left, step, direction
    action, step = new, 0
    time_left = actions[new][3] * 1000
    direction = random.choice([-1, 1])

# --- the loop ---
def animate():
    global x, direction, step, time_left
    frames, delay, speed, _ = actions[action]
    x += speed * direction
    if x <= 0:
        x, direction = 0, 1
    if x >= root.winfo_screenwidth() - 200:
        x, direction = root.winfo_screenwidth() - 200, -1
    if direction > 0 and action in mirrored:
        frames = mirrored[action]
    label.config(image=frames[step % len(frames)])
    root.geometry(f'+{x}+{y}')
    step += 1
    time_left -= delay 
    if time_left <= 0:
        if action == 'idle':
            choose(random.choice(['walk', 'run', 'play', 'sit', 'sleep']))
        else:
            choose('idle')
    root.after(delay, animate)

# --- clicking and dragging ---
moved = False

def press(event):
    global moved, grab_x, grab_y
    moved = False
    grab_x, grab_y = event.x, event.y

def drag(event):
    global x, y, moved
    if abs(event.x - grab_x) + abs(event.y - grab_y) > 5:
        moved = True
    if moved:
        choose('idle')
        x = event.x_root - grab_x
        y = event.y_root - grab_y
        root.geometry(f'+{x}+{y}')

def release(event):
    global y
    if moved:
        y = root.winfo_screenheight() - 200    # drop back to the floor
    else:
        choose('play')

# --- the right-click menu ---
menu = tk.Menu(root, tearoff=0)
for name in ['walk', 'run', 'play', 'sit', 'sleep']:
    menu.add_command(label=name.title(), command=lambda n=name: choose(n))
menu.add_separator()
menu.add_command(label='Quit', command=root.destroy)

label.bind('<ButtonPress-1>', press)
label.bind('<B1-Motion>', drag)
label.bind('<ButtonRelease-1>', release)
label.bind('<Button-3>', lambda event: menu.tk_popup(event.x_root, event.y_root))

animate()
root.mainloop()