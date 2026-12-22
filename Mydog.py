import pathlib
import tkinter as tk
from PIL import Image, ImageTk

KEY = '#ff00fe'                      # this colour becomes invisible

root = tk.Tk()
root.overrideredirect(True)          # no title bar or border
root.config(bg=KEY)
root.attributes('-topmost', True)    # stay above other apps
root.attributes('-transparentcolor', KEY)

folder = pathlib.Path(__file__).parent / 'frames'
sheet = Image.open(pathlib.Path(__file__).parent / 'Dog_Animation_Sprite_Sheet.png').convert('RGBA')
dog = sheet.crop((10, 68, 150, 246))

# put the dog on the invisible colour
picture = Image.new('RGB', dog.size, KEY)
solid = dog.getchannel('A').point(lambda v: 255 if v > 127 else 0)
picture.paste(dog, mask=solid)

photo = ImageTk.PhotoImage(picture)
label = tk.Label(root, image=photo, bg=KEY, bd=0)
label.pack()
label.bind('<Button-3>', lambda event: root.destroy())   # right-click quits

root.geometry('+300+300')            # position: across, down
root.mainloop()                      # keep the window open