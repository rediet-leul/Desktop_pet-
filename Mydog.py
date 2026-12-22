import pathlib
import tkinter as tk
from PIL import Image, ImageTk

KEY = '#ff00fe'

root = tk.Tk()
root.overrideredirect(True)
root.config(bg=KEY)
root.attributes('-topmost', True)
root.attributes('-transparentcolor', KEY)

folder = pathlib.Path(__file__).parent / 'frames'

def load(name, flip=False):
    dog = Image.open(folder / f'{name}.png').convert('RGBA')
    if flip:
        dog = dog.transpose(Image.FLIP_LEFT_RIGHT)       # mirror it
    picture = Image.new('RGB', (200, 200), KEY)
    solid = dog.getchannel('A').point(lambda v: 255 if v > 127 else 0)
    place = ((200 - dog.width) // 2, 200 - dog.height)
    picture.paste(dog, place, mask=solid)
    return ImageTk.PhotoImage(picture)

walk_left = [load(f'walk_{i}') for i in range(6)]
walk_right = [load(f'walk_{i}', flip=True) for i in range(6)]

label = tk.Label(root, bg=KEY, bd=0)
label.pack()
label.bind('<Button-3>', lambda event: root.destroy())

x = 300                                  # where the dog is, across
y = root.winfo_screenheight() - 200      # bottom of the screen
speed = -10                              # minus = left, plus = right
step = 0

def animate():
    global x, speed, step
    x += speed                                           # move a little
    if x <= 0 or x >= root.winfo_screenwidth() - 200:    # hit an edge?
        speed = -speed                                   # turn around
    frames = walk_left if speed < 0 else walk_right
    label.config(image=frames[step % 6])
    root.geometry(f'+{x}+{y}')
    step += 1
    root.after(130, animate)

animate()
root.mainloop()