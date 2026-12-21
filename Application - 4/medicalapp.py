# =====================================================================
# Medical Image Comparison System  (GUI Application)
# Exercise 4 : Image Arithmetic Operations
# Run : python medical_app.py
# =====================================================================

import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

# ----------------------- global variables ----------------------------
img1_color = None      # colour image 1
img2_color = None      # colour image 2
gray1 = None           # grayscale image 1
gray2 = None           # grayscale image 2

WORK_SIZE = (512, 512)     # both images are resized to this size
SHOW_SIZE = (280, 280)     # size of images shown on the screen

results_info = {}          # stores mean values for the table


# ----------------------- helper functions ----------------------------

def to_tk_image(cv_img):
    """Convert an OpenCV image into a Tkinter image so we can show it."""
    if len(cv_img.shape) == 2:                      # grayscale image
        rgb = cv2.cvtColor(cv_img, cv2.COLOR_GRAY2RGB)
    else:                                           # colour (BGR -> RGB)
        rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)                  # array -> PIL image
    pil_img = pil_img.resize(SHOW_SIZE)             # fit on screen
    return ImageTk.PhotoImage(pil_img)


def show_on(label, cv_img):
    """Display an OpenCV image inside a Tkinter label."""
    tk_img = to_tk_image(cv_img)
    label.config(image=tk_img)
    label.image = tk_img          # IMPORTANT: keep a reference


def images_ready():
    """Check both images are loaded before doing any operation."""
    if img1_color is None or img2_color is None:
        messagebox.showwarning("Wait", "Please load BOTH images first.")
        return False
    return True


# ----------------------- Step 1 and 2 : load -------------------------

def load_image(num):
    """Open file dialog, read the image, resize it, make grayscale copy."""
    global img1_color, img2_color, gray1, gray2

    path = filedialog.askopenfilename(
        title="Select medical image " + str(num),
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tif")])

    if path == "":                # user pressed cancel
        return

    img = cv2.imread(path)
    if img is None:
        messagebox.showerror("Error", "Could not read this image file.")
        return

    img = cv2.resize(img, WORK_SIZE)      # both images SAME size

    if num == 1:
        img1_color = img
        gray1 = cv2.cvtColor(img1_color, cv2.COLOR_BGR2GRAY)
        show_on(panel1, img1_color)
    else:
        img2_color = img
        gray2 = cv2.cvtColor(img2_color, cv2.COLOR_BGR2GRAY)
        show_on(panel2, img2_color)

    update_status()
    redraw_table()


def load_image1():
    load_image(1)


def load_image2():
    load_image(2)


def update_status():
    if img1_color is not None and img2_color is not None:
        status.set("Both images loaded and resized to 512 x 512. "
                   "Choose an operation below.")
    else:
        status.set("One image loaded. Please load the other image.")


# ----------------------- Steps 3, 4, 5 : operations ------------------

def finish_operation(op_key, detail, result):
    """Show the result and update the mean-intensity table."""
    show_on(panel3, result)
    result_title.set(detail)

    # mean is always measured on grayscale values
    if len(result.shape) == 2:
        mean_val = float(np.mean(result))
    else:
        mean_val = float(np.mean(cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)))

    results_info[op_key] = str(round(mean_val, 2)) + "   (" + detail + ")"
    redraw_table()


def do_addition():                                  # Step 3
    if not images_ready():
        return
    if mode.get() == "gray":
        result = cv2.add(gray1, gray2)
        detail = "Grayscale Addition"
    else:
        result = cv2.add(img1_color, img2_color)
        detail = "Colour Addition"
    finish_operation("Addition", detail, result)


def do_subtraction():                               # Step 4
    if not images_ready():
        return
    if mode.get() == "gray":
        result = cv2.subtract(gray1, gray2)
        detail = "Grayscale Subtraction"
    else:
        result = cv2.subtract(img1_color, img2_color)
        detail = "Colour Subtraction"
    finish_operation("Subtraction", detail, result)


def do_blending():                                  # Step 5
    if not images_ready():
        return
    w = weight.get() / 100.0          # slider 0-100 -> 0.0 - 1.0
    if mode.get() == "gray":
        a, b = gray1, gray2
        kind = "Grayscale"
    else:
        a, b = img1_color, img2_color
        kind = "Colour"
    result = cv2.addWeighted(a, w, b, 1 - w, 0)
    detail = kind + " Blending (" + str(w) + " / " + str(round(1 - w, 2)) + ")"
    finish_operation("Blending", detail, result)


# ----------------------- Step 6 : show all results -------------------

def make_grid(images, titles):
    """Join 8 images into one big window with a title on each image."""
    cell = 256
    bar_h = 30
    cells = []
    for img, title in zip(images, titles):
        if len(img.shape) == 2:                     # gray -> 3 channels
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        img = cv2.resize(img, (cell, cell))
        bar = np.zeros((bar_h, cell, 3), dtype=np.uint8)   # black title bar
        cv2.putText(bar, title, (5, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cells.append(np.vstack([bar, img]))
    row1 = np.hstack(cells[0:4])
    row2 = np.hstack(cells[4:8])
    return np.vstack([row1, row2])


def show_all_results():
    if not images_ready():
        return

    add_gray    = cv2.add(gray1, gray2)
    sub_gray    = cv2.subtract(gray1, gray2)
    blend_gray  = cv2.addWeighted(gray1, 0.5, gray2, 0.5, 0)

    add_color   = cv2.add(img1_color, img2_color)
    sub_color   = cv2.subtract(img1_color, img2_color)
    blend_color = cv2.addWeighted(img1_color, 0.5, img2_color, 0.5, 0)

    grid = make_grid(
        [img1_color, img2_color, add_gray, sub_gray,
         blend_gray, add_color, sub_color, blend_color],
        ["Original Image 1", "Original Image 2", "Gray Addition", "Gray Subtraction",
         "Gray Blending", "Colour Addition", "Colour Subtraction", "Colour Blending"])

    cv2.imwrite("all_results.jpg", grid)      # saved for your report
    messagebox.showinfo("Saved", "All 8 results saved as all_results.jpg\n"
                                 "Press any key on the image window to close it.")
    cv2.imshow("All Results", grid)
    cv2.waitKey(0)                            # wait until a key is pressed
    cv2.destroyAllWindows()


# ----------------------- Step 7 : analysis table ---------------------

def redraw_table():
    table.delete("1.0", tk.END)
    if gray1 is None or gray2 is None:
        table.insert(tk.END, "Load both images to see the analysis.")
        return

    text  = "MEAN PIXEL INTENSITY TABLE   (0 = black, 255 = white)\n"
    text += "-" * 60 + "\n"
    text += "Original Image 1".ljust(18) + " : " + str(round(float(np.mean(gray1)), 2)) + "\n"
    text += "Original Image 2".ljust(18) + " : " + str(round(float(np.mean(gray2)), 2)) + "\n"

    for op in ["Addition", "Subtraction", "Blending"]:
        if op in results_info:
            text += op.ljust(18) + " : " + results_info[op] + "\n"

    table.insert(tk.END, text)


# =====================================================================
#                        BUILD THE WINDOW
# =====================================================================
root = tk.Tk()
root.title("Medical Image Comparison System - Exercise 4")
root.geometry("1050x760")
root.configure(bg="#f0f0f0")

mode          = tk.StringVar(value="colour")   # colour / gray
status        = tk.StringVar(value="Please load Image 1 and Image 2.")
result_title  = tk.StringVar(value="Result will appear here")
weight        = tk.IntVar(value=50)            # blend weight slider
cap1          = tk.StringVar(value="Original Image 1")
cap2          = tk.StringVar(value="Original Image 2")

# ---- top : load buttons ----
top = tk.Frame(root, bg="#f0f0f0")
top.pack(pady=10)
tk.Button(top, text="Load Image 1", command=load_image1,
          width=16, bg="#4a7abc", fg="white",
          font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)
tk.Button(top, text="Load Image 2", command=load_image2,
          width=16, bg="#4a7abc", fg="white",
          font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)

# ---- middle : three image panels ----
def make_panel(parent, caption_var):
    frame = tk.Frame(parent, bg="#f0f0f0")
    frame.pack(side=tk.LEFT, padx=12)
    tk.Label(frame, textvariable=caption_var,
             font=("Arial", 10, "bold"), bg="#f0f0f0").pack(pady=3)

    # grey placeholder picture of the same size as the real images
    blank = np.full((SHOW_SIZE[1], SHOW_SIZE[0], 3), 217, dtype=np.uint8)
    placeholder = to_tk_image(blank)

    panel = tk.Label(frame, image=placeholder, bg="#d9d9d9")
    panel.image = placeholder       # keep reference so it is not deleted
    panel.pack()
    return panel

middle = tk.Frame(root, bg="#f0f0f0")
middle.pack(pady=5)
panel1 = make_panel(middle, cap1)
panel2 = make_panel(middle, cap2)
panel3 = make_panel(middle, result_title)

# ---- controls : mode, operation buttons, blend slider ----
ctrl = tk.Frame(root, bg="#f0f0f0")
ctrl.pack(pady=10)

tk.Label(ctrl, text="Mode:", bg="#f0f0f0",
         font=("Arial", 10, "bold")).pack(side=tk.LEFT)
tk.Radiobutton(ctrl, text="Colour", variable=mode, value="colour",
               bg="#f0f0f0").pack(side=tk.LEFT)
tk.Radiobutton(ctrl, text="Grayscale", variable=mode, value="gray",
               bg="#f0f0f0").pack(side=tk.LEFT, padx=(0, 15))

tk.Button(ctrl, text="Addition", command=do_addition,
          width=11, bg="#e8a13c").pack(side=tk.LEFT, padx=4)
tk.Button(ctrl, text="Subtraction", command=do_subtraction,
          width=11, bg="#e8a13c").pack(side=tk.LEFT, padx=4)
tk.Button(ctrl, text="Blend", command=do_blending,
          width=11, bg="#e8a13c").pack(side=tk.LEFT, padx=4)

tk.Label(ctrl, text="  Image 1 weight:", bg="#f0f0f0").pack(side=tk.LEFT, padx=(15, 2))
tk.Scale(ctrl, from_=0, to=100, orient=tk.HORIZONTAL,
         variable=weight, length=150, bg="#f0f0f0").pack(side=tk.LEFT)

tk.Button(ctrl, text="Show All Results", command=show_all_results,
          width=15, bg="#4cae4c", fg="white",
          font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=15)

# ---- bottom : status bar + analysis table ----
tk.Label(root, textvariable=status, bg="#fff3cd",
         font=("Arial", 10)).pack(fill=tk.X, padx=10, pady=(5, 0))

table = tk.Text(root, height=8, font=("Consolas", 10), bg="#ffffff")
table.pack(fill=tk.X, padx=10, pady=8)
redraw_table()

root.mainloop()