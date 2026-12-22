import pathlib
import tkinter as tk
from PIL import Image, ImageTk

KEY = '#ff00fe'                      # this colour becomes invisible

# --- the window ---
root = tk.Tk()
root.overrideredirect(True)          # no title bar or border
root.config(bg=KEY)
root.attributes('-topmost', True)    # stay above other apps
root.attributes('-transparentcolor', KEY)

folder = pathlib.Path(__file__).parent / 'frames'

# --- prepare one picture ---
def load(name):
    dog = Image.open(folder / f'{name}.png').convert('RGBA')
    picture = Image.new('RGB', (200, 200), KEY)
    solid = dog.getchannel('A').point(lambda v: 255 if v > 127 else 0)
    place = ((200 - dog.width) // 2, 200 - dog.height)   # centred, feet at bottom
    picture.paste(dog, place, mask=solid)
    return ImageTk.PhotoImage(picture)

frames = [load(f'idle_{i}') for i in range(4)]
order = [0, 0, 0, 0, 0, 0, 1, 2, 3, 1]   # mostly eyes open, then a blink
step = 0

label = tk.Label(root, bg=KEY, bd=0)
label.pack()
label.bind('<Button-3>', lambda event: root.destroy())   # right-click quits

# --- the blinking ---
def animate():
    global step
    label.config(image=frames[order[step % len(order)]])
    step += 1
    root.after(160, animate)         # next picture in 160 milliseconds

animate()
root.geometry('+300+300')            # position: across, down
root.mainloop()                      # keep the window open