import os
import tkinter as tk
from tkinter import filedialog, messagebox

import cv2
import numpy as np
from PIL import Image, ImageTk

# The original image is stored here after the user selects a file.
original = None
os.makedirs("output", exist_ok=True)


def select_image():
    global original
    path = filedialog.askopenfilename(
        title="Select an image",
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp"), ("All files", "*.*")]
    )
    if not path:
        return

    image = cv2.imread(path)
    if image is None:
        messagebox.showerror("Error", "Could not open the selected image.")
        return

    original = image
    show_original()
    result_label.config(image="", text="Choose a transformation")
    result_label.image = None
    status.config(text="Image loaded. Choose a mode and transformation.")


def selected_image():
    if mode.get() == "Grayscale":
        return cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
    return original.copy()


def display_image(image, label):
    # Convert OpenCV's BGR colour format to RGB for Tkinter.
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    else:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    picture = Image.fromarray(image)
    picture.thumbnail((350, 250))
    photo = ImageTk.PhotoImage(picture)
    label.config(image=photo, text="")
    label.image = photo  # Keep a reference so the image stays visible.


def show_original():
    if original is not None:
        display_image(selected_image(), original_label)
        result_label.config(image="", text="Choose a transformation")
        result_label.image = None


def get_shifts():
    try:
        return int(x_entry.get()), int(y_entry.get())
    except ValueError:
        messagebox.showerror("Invalid input", "Enter whole numbers for X and Y shifts.")
        return None


def transform(image, operation, value, shift_x, shift_y):
    height, width = image.shape[:2]

    if operation == "scale":
        new_width = max(1, int(width * value / 100))
        new_height = max(1, int(height * value / 100))
        return cv2.resize(image, (new_width, new_height))

    if operation == "translation":
        matrix = np.float32([[1, 0, shift_x], [0, 1, shift_y]])
        return cv2.warpAffine(image, matrix, (width, height))

    if operation == "rotation":
        centre = (width / 2, height / 2)
        matrix = cv2.getRotationMatrix2D(centre, value, 1.0)
        return cv2.warpAffine(image, matrix, (width, height))


def apply_transform(operation, value=0):
    if original is None:
        messagebox.showwarning("No image", "Please select an image first.")
        return

    shifts = get_shifts() if operation == "translation" else (0, 0)
    if shifts is None:
        return

    image = selected_image()
    result = transform(image, operation, value, shifts[0], shifts[1])
    display_image(image, original_label)
    display_image(result, result_label)

    if operation == "translation":
        name = "translation"
    else:
        name = operation + "_" + str(value)
    path = os.path.join("output", mode.get().lower() + "_" + name + ".png")

    if cv2.imwrite(path, result):
        status.config(text="Saved: " + path)
    else:
        messagebox.showerror("Save error", "Could not save " + path)


def save_all():
    if original is None:
        messagebox.showwarning("No image", "Please select an image first.")
        return
    shifts = get_shifts()
    if shifts is None:
        return

    operations = [("scale", 50), ("scale", 150), ("scale", 200),
                  ("translation", 0), ("rotation", 45),
                  ("rotation", 90), ("rotation", 180)]

    for image_mode in ["colour", "grayscale"]:
        if image_mode == "grayscale":
            image = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
        else:
            image = original.copy()
        for operation, value in operations:
            result = transform(image, operation, value, shifts[0], shifts[1])
            name = operation if operation == "translation" else operation + "_" + str(value)
            path = os.path.join("output", image_mode + "_" + name + ".png")
            if not cv2.imwrite(path, result):
                messagebox.showerror("Save error", "Could not save " + path)
                return

    status.config(text="Saved all 14 transformed images in the output folder.")
    messagebox.showinfo("Saved", "All colour and grayscale results are in the output folder.")


window = tk.Tk()
window.title("Geometric Image Editing Application")
window.geometry("780x650")
window.configure(bg="#F3F6FB")

background = "#F3F6FB"
panel = "#FFFFFF"
text_colour = "#1F2937"
muted_text = "#64748B"
primary = "#2563EB"
primary_dark = "#1D4ED8"
teal = "#0F766E"
purple = "#7C3AED"

heading = tk.Label(
    window,
    text="Geometric Image Editing",
    font=("Segoe UI", 18, "bold"),
    bg=background,
    fg=text_colour
)
heading.pack(pady=10)

top = tk.Frame(window, bg=panel, padx=10, pady=8)
top.pack(pady=5)
tk.Button(
    top,
    text="Select Image",
    command=select_image,
    bg=primary,
    fg="white",
    activebackground=primary_dark,
    activeforeground="white",
    relief="flat",
    padx=12,
    pady=6,
    cursor="hand2"
).pack(side="left", padx=10)
tk.Label(top, text="Image mode:", bg=panel, fg=text_colour).pack(side="left")
mode = tk.StringVar(value="Colour")
tk.Radiobutton(
    top, text="Colour", variable=mode, value="Colour", command=show_original,
    bg=panel, fg=text_colour, selectcolor="#DBEAFE", activebackground=panel,
    cursor="hand2"
).pack(side="left", padx=5)
tk.Radiobutton(
    top, text="Grayscale", variable=mode, value="Grayscale", command=show_original,
    bg=panel, fg=text_colour, selectcolor="#DBEAFE", activebackground=panel,
    cursor="hand2"
).pack(side="left", padx=5)

preview = tk.Frame(window)
preview.pack(pady=10)
left = tk.LabelFrame(
    preview, text="Original", width=360, height=270,
    bg=panel, fg=text_colour, font=("Segoe UI", 10, "bold")
)
left.pack(side="left", padx=5)
left.pack_propagate(False)
original_label = tk.Label(left, text="Select an image", bg=panel, fg=muted_text)
original_label.pack(expand=True)
right = tk.LabelFrame(
    preview, text="Transformed", width=360, height=270,
    bg=panel, fg=text_colour, font=("Segoe UI", 10, "bold")
)
right.pack(side="left", padx=5)
right.pack_propagate(False)
result_label = tk.Label(right, text="Choose a transformation", bg=panel, fg=muted_text)
result_label.pack(expand=True)

scale_frame = tk.Frame(window, bg=background)
scale_frame.pack(pady=5)
tk.Label(scale_frame, text="Scaling:", width=12, bg=background, fg=text_colour).pack(side="left")
for percentage in [50, 150, 200]:
    tk.Button(scale_frame, text=str(percentage) + "%", width=8,
              command=lambda p=percentage: apply_transform("scale", p),
              bg=teal, fg="white", activebackground="#115E59",
              activeforeground="white", relief="flat", pady=5,
              cursor="hand2").pack(side="left", padx=3)

translation_frame = tk.Frame(window, bg=background)
translation_frame.pack(pady=5)
tk.Label(translation_frame, text="Translation:", bg=background, fg=text_colour).pack(side="left", padx=5)
tk.Label(translation_frame, text="X:", bg=background, fg=text_colour).pack(side="left")
x_entry = tk.Entry(translation_frame, width=6, justify="center", relief="solid")
x_entry.insert(0, "50")
x_entry.pack(side="left")
tk.Label(translation_frame, text="Y:", bg=background, fg=text_colour).pack(side="left", padx=(8, 0))
y_entry = tk.Entry(translation_frame, width=6, justify="center", relief="solid")
y_entry.insert(0, "30")
y_entry.pack(side="left")
tk.Button(
    translation_frame,
    text="Translate",
    command=lambda: apply_transform("translation"),
    bg="#0891B2",
    fg="white",
    activebackground="#0E7490",
    activeforeground="white",
    relief="flat",
    padx=10,
    pady=5,
    cursor="hand2"
).pack(side="left", padx=8)

rotation_frame = tk.Frame(window, bg=background)
rotation_frame.pack(pady=5)
tk.Label(rotation_frame, text="Rotation:", width=12, bg=background, fg=text_colour).pack(side="left")
for angle in [45, 90, 180]:
    tk.Button(rotation_frame, text=str(angle) + "°", width=8,
              command=lambda a=angle: apply_transform("rotation", a),
              bg=purple, fg="white", activebackground="#6D28D9",
              activeforeground="white", relief="flat", pady=5,
              cursor="hand2").pack(side="left", padx=3)

tk.Button(
    window,
    text="Save All Results (Colour and Grayscale)",
    command=save_all,
    bg="#16A34A",
    fg="white",
    activebackground="#15803D",
    activeforeground="white",
    relief="flat",
    padx=14,
    pady=8,
    font=("Segoe UI", 10, "bold"),
    cursor="hand2"
).pack(pady=10)
status = tk.Label(
    window,
    text="Select an image to begin.",
    fg="#1D4ED8",
    bg=background,
    font=("Segoe UI", 9)
)
status.pack(pady=5)

window.mainloop()
