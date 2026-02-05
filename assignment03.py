# importing the window tool
import tkinter as tk
# importing pop-up boxes and file tools
from tkinter import filedialog, messagebox, simpledialog
# importing open cv as cv
import cv2 as cv
# importing math tools for pictures
import numpy as np
# importing tools to help show photos on labels
from PIL import Image, ImageTk

# this class handles the brain of the app


class PictureLogic:
    # starting up the class and setting up empty variables
    def __init__(self):
        # this variable holds the actual photo data
        self.image = None
        # this list keeps history to undo when we need
        self.history = []
        # this list keeps undone steps for the redo button
        self.redo_stack = []

    # taking a picture of the current photo to save it in history
    def save_step(self):
        # checking if a photo is loaded before saving
        if self.image is not None:
            # adding a copy of the current photo to our history list
            self.history.append(self.image.copy())
            # clearing redo stack because a new change was made
            self.redo_stack = []
            # if the list has more than 10 items, remove the oldest one
            if len(self.history) > 10:
                self.history.pop(0)

    # removing the current photo and going back to the last version
    def undo(self):
        # checking if we have enough steps to go back
        if len(self.history) > 1:
            # move current photo to redo pile
            self.redo_stack.append(self.history.pop())
            # setting the main image to the one that was saved before it
            self.image = self.history[-1].copy()
            return True
        return False

    # grabbing the photo we just undid and putting it back
    def redo(self):
        # checking if there is anything in the redo pile
        if self.redo_stack:
            # take the photo out of redo
            undone_photo = self.redo_stack.pop()
            # put it back in history
            self.history.append(undone_photo)
            # make it the current image
            self.image = undone_photo.copy()
            return True
        return False

    # reading the photo file from the computer path
    def load(self, path):
        # reading the photo file
        self.image = cv.imread(path)
        # checking if the photo actually opened
        if self.image is not None:
            # clearing the old history and redo pile
            self.history = []
            self.redo_stack = []
            # saving this first version as step zero
            self.save_step()
            return True
        return False

    # turning colors into black and white
    def make_gray(self):
        if self.image is not None:
            self.save_step()
            # changing color format to gray
            temp = cv.cvtColor(self.image, cv.COLOR_BGR2GRAY)
            # turning it back to color format so window can read it
            self.image = cv.cvtColor(temp, cv.COLOR_GRAY2BGR)

    # smudging the pixels to make it look blurry
    def make_blur(self, amount):
        if self.image is not None:
            self.save_step()
            # turning slider value to a whole number
            val = int(amount)
            # blur math needs an odd number
            if val % 2 == 0:
                val += 1
            self.image = cv.GaussianBlur(self.image, (val, val), 0)

    # finding sharp lines in the picture
    def find_edges(self):
        if self.image is not None:
            self.save_step()
            # looking for edges
            temp = cv.Canny(self.image, 100, 200)
            self.image = cv.cvtColor(temp, cv.COLOR_GRAY2BGR)

    # making the photo brighter or darker
    def change_light(self, val):
        if self.image is not None:
            self.save_step()
            # adding brightness using beta variable
            self.image = cv.convertScaleAbs(self.image, alpha=1, beta=int(val))

    # making colors pop more or less
    def change_contrast(self, val):
        if self.image is not None:
            self.save_step()
            # multiplying pixels using alpha variable
            self.image = cv.convertScaleAbs(
                self.image, alpha=float(val), beta=0)

    # turning the pixels sideways or upside down
    def flip(self, mode):
        if self.image is not None:
            self.save_step()
            self.image = cv.flip(self.image, mode)
    # Rotating the image by 90 degrees clockwise
    def rotate_90(self):
        if self.image is not None:
            self.save_step()
            # Uses OpenCV built-in rotation
            self.image = cv.rotate(self.image, cv.ROTATE_90_CLOCKWISE)

    # changing the width and height of the pixel
    def resize(self, w, h):
        if self.image is not None:
            self.save_step()
            self.image = cv.resize(self.image, (w, h))

            # this class builds the side panel with buttons


class SideBar:
    # setting up the sidebar buttons and sliders
    def __init__(self, parent, app):
        # linking this sidebar to the main app
        self.app = app
        # making the frame for the sidebar box
        self.frame = tk.Frame(parent, bd=2, relief="ridge")
        # sticking the sidebar to the left side
        self.frame.pack(side="left", fill="y", padx=5, pady=5)
        # creating the labels and buttons
        tk.Label(self.frame, text="Filters", font=("Arial", 10, "bold")).pack()
        tk.Button(self.frame, text="Gray", command=app.do_gray).pack(fill="x")
        tk.Button(self.frame, text="Edges",
                  command=app.do_edges).pack(fill="x")
        # brightness slider variables
        tk.Label(self.frame, text="Brightness:").pack()
        self.bright_slide = tk.Scale(
            self.frame, from_=-100, to=100, orient="horizontal")
        self.bright_slide.pack()
        # calling the light function
        tk.Button(self.frame, text="Apply Light",
                  command=self.send_light).pack(fill="x")
        # contrast slider variables
        tk.Label(self.frame, text="Contrast:").pack()
        self.cont_slide = tk.Scale(
            self.frame, from_=1.0, to=3.0, resolution=0.1, orient="horizontal")
        self.cont_slide.pack()
        # calling the contrast function
        tk.Button(self.frame, text="Apply Contrast",
                  command=self.send_contrast).pack(fill="x")
        # flip sideways button
        tk.Button(self.frame, text="Flip Horizontal",
                  command=self.send_flip).pack(fill="x", pady=5)
        # Transform Buttons
        tk.Label(self.frame, text="Transform", font=("Arial", 10, "bold")).pack(pady=(10, 0))
        tk.Button(self.frame, text="Rotate 90°", command=app.do_rotate).pack(fill="x")
        # resize button
        tk.Button(self.frame, text="Resize Image",
                  command=app.do_resize).pack(fill="x", pady=10)
    # these functions help avoid using lambda

    def send_light(self):
        # getting value from slider and sending to app
        self.app.do_light(self.bright_slide.get())

    def send_contrast(self):
        # getting value from slider and sending to app
        self.app.do_contrast(self.cont_slide.get())

    def send_flip(self):
        # sending mode 1 for horizontal flip
        self.app.do_flip(1)
# this class builds the main window and connects everything
class PhotoApp:
    # setting up the window, logic, and screen
    def __init__(self, root):
        # saving the root window
        self.root = root
        self.root.title("My Photo Editor")
        self.root.geometry("1100x750")
        # connecting the brain of the app
        self.logic = PictureLogic()
        # building the top menu bar
        self.menu = tk.Menu(root)
        root.config(menu=self.menu)
        # file menu options
        file_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open", command=self.open_file)
        file_menu.add_command(label="Save", command=self.save_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=root.quit)
 
        # edit menu options
        edit_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.do_undo)
        edit_menu.add_command(label="Redo", command=self.do_redo)
 
        # setting up sidebar and the picture display
        self.sidebar = SideBar(root, self)
        self.canvas = tk.Label(root, text="Open a photo", bg="grey")
        self.canvas.pack(expand=True, fill="both")
 
        # status bar for information at bottom
        self.status = tk.Label(root, text="Ready", bd=1, relief="sunken", anchor="w")
        self.status.pack(side="bottom", fill="x")
    
    # opening the file dialog to pick a picture
    def open_file(self):
        path = filedialog.askopenfilename()
        if path:
            if self.logic.load(path):
                self.show()
                self.status.config(text=f"File: {path}")
 
    # saving the picture to the computer
    def save_file(self):
        if self.logic.image is not None:
            path = filedialog.asksaveasfilename(defaultextension=".jpg")
            if path:
                cv.imwrite(path, self.logic.image)
                messagebox.showinfo("Success", "Saved!")
 
    # running the math functions and updating screen
    def do_gray(self): self.logic.make_gray(); self.show()
    def do_edges(self): self.logic.find_edges(); self.show()
    def do_light(self, val): self.logic.change_light(val); self.show()
    def do_contrast(self, val): self.logic.change_contrast(val); self.show()
    def do_flip(self, mode): self.logic.flip(mode); self.show()
    # function for the rotate button
    def do_rotate(self): 
        self.logic.rotate_90()
        self.show()
    # resizing based on user input
    def do_resize(self):
        # asking for width and height in pop-up boxes
        w = simpledialog.askinteger("Input", "Enter Width:")
        h = simpledialog.askinteger("Input", "Enter Height:")
        if w and h:
            self.logic.resize(w, h)
            self.show()
 
    # going back one step
    def do_undo(self):
        if self.logic.undo(): self.show()
        else: messagebox.showwarning("Warning", "Nothing to undo")
 
    # going forward one step
    def do_redo(self):
        if self.logic.redo(): self.show()
        else: messagebox.showwarning("Warning", "Nothing to redo")
 
    # drawing the photo on the screen
    def show(self):
        # changing BGR color to RGB
        rgb = cv.cvtColor(self.logic.image, cv.COLOR_BGR2RGB)
        # turning data into picture object
        img = Image.fromarray(rgb)
        # making sure it fits the screen size
        img.thumbnail((800, 600))
        # making picture ready for label
        self.tk_pic = ImageTk.PhotoImage(img)
        # clearing old text and showing picture
        self.canvas.config(image=self.tk_pic, text="")
        # showing height and width at the bottom
        h, w = self.logic.image.shape[:2]
        self.status.config(text=f"Size: {w}x{h}")
 
# running the application
if __name__ == "__main__":
    # starting the window box
    root = tk.Tk()
    # starting our app class
    app = PhotoApp(root)
    # keeping the window open
    root.mainloop()