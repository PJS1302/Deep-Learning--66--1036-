import cv2
import numpy as np
import tkinter as tk
import os
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class MedicalImageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Medical Image Histogram Equalization - Application 5")
        self.root.geometry("1350x850")
        self.root.configure(bg="#f0f4f8")

        # Storage for images
        self.gray_orig = None
        self.gray_eq = None
        self.color_orig_bgr = None
        self.color_eq_bgr = None

        self.create_widgets()

    # ---------- Step 1: Create Application UI ----------
    def create_widgets(self):
        header = tk.Label(self.root, text="Medical Image Histogram Analysis & Histogram Equalization",
                          font=("Arial", 16, "bold"), bg="#0b5394", fg="white", pady=10)
        header.pack(fill=tk.X)

        # Control Buttons
        btn_frame = tk.Frame(self.root, bg="#f0f4f8", pady=10)
        btn_frame.pack(fill=tk.X)

        tk.Button(btn_frame, text="Upload Grayscale Image", command=self.upload_gray,
                  bg="#0b5394", fg="white", font=("Arial", 10, "bold"), padx=15, pady=5).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Upload Colour Image", command=self.upload_color,
                  bg="#0b5394", fg="white", font=("Arial", 10, "bold"), padx=15, pady=5).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Save Enhanced Image", command=self.save_result,
                  bg="#388e3c", fg="white", font=("Arial", 10, "bold"), padx=15, pady=5).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Clear All", command=self.clear_all,
                  bg="#e65100", fg="white", font=("Arial", 10, "bold"), padx=15, pady=5).pack(side=tk.LEFT, padx=10)

        # Info Label
        self.info_label = tk.Label(self.root, text="Upload a low-contrast grayscale or colour medical image to begin analysis.",
                                   bg="#fff3cd", fg="#664d03", font=("Arial", 10), anchor="w", padx=10, pady=5)
        self.info_label.pack(fill=tk.X, padx=10, pady=5)

        # Tabs: Step 3 & 9 Display
        self.notebook = ttk.Notebook(self.root)
        self.tab_results = ttk.Frame(self.notebook)
        self.tab_gray = ttk.Frame(self.notebook)
        self.tab_color = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_results, text="   ALL RESULTS   ")
        self.notebook.add(self.tab_gray, text="   GRAYSCALE ANALYSIS   ")
        self.notebook.add(self.tab_color, text="   COLOUR ANALYSIS (YCrCb)   ")
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.create_results_tab()
        self.create_gray_tab()
        self.create_color_tab()

        # Status / Metrics - Step 11 & 12 Compare & Analyse
        self.status_text = tk.Label(self.root, text="Metrics: Mean | Std Dev (Contrast) | Dynamic Range will appear here",
                                    bg="#e8f0fe", fg="#0b5394", font=("Consolas", 9), anchor="w", padx=10, pady=6)
        self.status_text.pack(fill=tk.X, padx=10, pady=5)

    def create_results_tab(self):
        # 2 rows x 4 columns: Original | Original Histogram | Enhanced | Enhanced Histogram
        self.lbl_all_gray_orig = tk.Label(self.tab_results, text="Original Grayscale\n[Upload Image]",
                                          bg="black", fg="white")
        self.lbl_all_gray_orig.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        self.lbl_all_gray_eq = tk.Label(self.tab_results, text="Equalized Grayscale\n[Enhanced]",
                                        bg="black", fg="white")
        self.lbl_all_gray_eq.grid(row=0, column=2, padx=5, pady=5, sticky="nsew")
        self.lbl_all_color_orig = tk.Label(self.tab_results, text="Original Colour\n[Upload Image]",
                                           bg="black", fg="white")
        self.lbl_all_color_orig.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self.lbl_all_color_eq = tk.Label(self.tab_results, text="Equalized Colour\n[Enhanced]",
                                         bg="black", fg="white")
        self.lbl_all_color_eq.grid(row=1, column=2, padx=5, pady=5, sticky="nsew")

        self.fig_all_gray_orig = Figure(figsize=(3.7, 2.5), dpi=100)
        self.ax_all_gray_orig = self.fig_all_gray_orig.add_subplot(111)
        self.canvas_all_gray_orig = FigureCanvasTkAgg(self.fig_all_gray_orig, master=self.tab_results)
        self.canvas_all_gray_orig.get_tk_widget().grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        self.fig_all_gray_eq = Figure(figsize=(3.7, 2.5), dpi=100)
        self.ax_all_gray_eq = self.fig_all_gray_eq.add_subplot(111)
        self.canvas_all_gray_eq = FigureCanvasTkAgg(self.fig_all_gray_eq, master=self.tab_results)
        self.canvas_all_gray_eq.get_tk_widget().grid(row=0, column=3, padx=5, pady=5, sticky="nsew")

        self.fig_all_color_orig = Figure(figsize=(3.7, 2.5), dpi=100)
        self.ax_all_color_orig = self.fig_all_color_orig.add_subplot(111)
        self.canvas_all_color_orig = FigureCanvasTkAgg(self.fig_all_color_orig, master=self.tab_results)
        self.canvas_all_color_orig.get_tk_widget().grid(row=1, column=1, padx=5, pady=5, sticky="nsew")

        self.fig_all_color_eq = Figure(figsize=(3.7, 2.5), dpi=100)
        self.ax_all_color_eq = self.fig_all_color_eq.add_subplot(111)
        self.canvas_all_color_eq = FigureCanvasTkAgg(self.fig_all_color_eq, master=self.tab_results)
        self.canvas_all_color_eq.get_tk_widget().grid(row=1, column=3, padx=5, pady=5, sticky="nsew")

        for column in range(4):
            self.tab_results.grid_columnconfigure(column, weight=1)
        self.tab_results.grid_rowconfigure(0, weight=1)
        self.tab_results.grid_rowconfigure(1, weight=1)

    def create_gray_tab(self):
        # 2x2 Grid: Original Image | Original Histogram
        #           Enhanced Image | Enhanced Histogram
        self.lbl_gray_orig = tk.Label(self.tab_gray, text="Original Image\n[Upload Grayscale Image]", bg="black", fg="white", width=50, height=15)
        self.lbl_gray_orig.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.lbl_gray_eq = tk.Label(self.tab_gray, text="Enhanced Image\n[Histogram Equalized]", bg="black", fg="white", width=50, height=15)
        self.lbl_gray_eq.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        # Histograms - Step 5 & 10
        self.fig_gray_orig = Figure(figsize=(5, 2.8), dpi=100)
        self.ax_gray_orig = self.fig_gray_orig.add_subplot(111)
        self.canvas_gray_orig = FigureCanvasTkAgg(self.fig_gray_orig, master=self.tab_gray)
        self.canvas_gray_orig.get_tk_widget().grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.ax_gray_orig.set_title("Original Grayscale Histogram", fontsize=10)
        self.ax_gray_orig.set_xlim([0,255])

        self.fig_gray_eq = Figure(figsize=(5, 2.8), dpi=100)
        self.ax_gray_eq = self.fig_gray_eq.add_subplot(111)
        self.canvas_gray_eq = FigureCanvasTkAgg(self.fig_gray_eq, master=self.tab_gray)
        self.canvas_gray_eq.get_tk_widget().grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        self.ax_gray_eq.set_title("Equalized Grayscale Histogram", fontsize=10)
        self.ax_gray_eq.set_xlim([0,255])

        self.tab_gray.grid_columnconfigure(0, weight=1)
        self.tab_gray.grid_columnconfigure(1, weight=1)

    def create_color_tab(self):
        self.lbl_color_orig = tk.Label(self.tab_color, text="Original Colour Image\n[Upload Colour Image]", bg="black", fg="white", width=50, height=15)
        self.lbl_color_orig.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.lbl_color_eq = tk.Label(self.tab_color, text="Enhanced Colour Image\n[Y-Channel Equalized]", bg="black", fg="white", width=50, height=15)
        self.lbl_color_eq.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        # Step 6: Colour RGB Histogram
        self.fig_color_orig = Figure(figsize=(5, 2.8), dpi=100)
        self.ax_color_orig = self.fig_color_orig.add_subplot(111)
        self.canvas_color_orig = FigureCanvasTkAgg(self.fig_color_orig, master=self.tab_color)
        self.canvas_color_orig.get_tk_widget().grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.ax_color_orig.set_title("Original Colour Histogram (R-G-B)", fontsize=10)
        self.ax_color_orig.set_xlim([0,255])

        self.fig_color_eq = Figure(figsize=(5, 2.8), dpi=100)
        self.ax_color_eq = self.fig_color_eq.add_subplot(111)
        self.canvas_color_eq = FigureCanvasTkAgg(self.fig_color_eq, master=self.tab_color)
        self.canvas_color_eq.get_tk_widget().grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        self.ax_color_eq.set_title("Enhanced Colour Histogram (R-G-B)", fontsize=10)
        self.ax_color_eq.set_xlim([0,255])

        self.tab_color.grid_columnconfigure(0, weight=1)
        self.tab_color.grid_columnconfigure(1, weight=1)

    # ---------- Step 2: Load Images via UPLOAD DIALOG ----------
    def upload_gray(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif")])
        if not path: return
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            messagebox.showerror("Error", "Could not read image")
            return
        self.gray_orig = img
        self.info_label.config(text=f"Loaded Grayscale Image: {path}")
        self.process_gray()
        self.notebook.select(self.tab_results)

    def upload_color(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif")])
        if not path: return
        img = cv2.imread(path, cv2.IMREAD_COLOR)
        if img is None:
            messagebox.showerror("Error", "Could not read image")
            return
        self.color_orig_bgr = img
        # Also create grayscale version for gray tab convenience
        self.gray_orig = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        self.info_label.config(text=f"Loaded Colour Image: {path}")
        self.process_color()
        self.process_gray() # also update gray tab
        self.notebook.select(self.tab_results)

    # ---------- Step 5, 7, 10: Grayscale Analysis & Equalization ----------
    def process_gray(self):
        if self.gray_orig is None: return
        # Step 5: Original Histogram
        hist_orig = cv2.calcHist([self.gray_orig], [0], None, [256], [0,256])
        # Step 7: Histogram Equalization
        self.gray_eq = cv2.equalizeHist(self.gray_orig)
        hist_eq = cv2.calcHist([self.gray_eq], [0], None, [256], [0,256])

        # Display Images - Step 3 & 9
        self.display_image(self.lbl_gray_orig, self.gray_orig, is_gray=True)
        self.display_image(self.lbl_gray_eq, self.gray_eq, is_gray=True)

        # Plot Histograms - Step 10
        self.plot_gray_hist(self.ax_gray_orig, hist_orig, "dimgray", "Original")
        self.canvas_gray_orig.draw()
        self.plot_gray_hist(self.ax_gray_eq, hist_eq, "steelblue", "Equalized")
        self.canvas_gray_eq.draw()
        self.update_all_gray()

        # Step 11 & 12: Compare Metrics
        m1, s1 = np.mean(self.gray_orig), np.std(self.gray_orig)
        m2, s2 = np.mean(self.gray_eq), np.std(self.gray_eq)
        self.status_text.config(text=f"GRAYSCALE METRICS -> Original: Mean={m1:.1f} Contrast(Std)={s1:.1f} | Equalized: Mean={m2:.1f} Contrast(Std)={s2:.1f} | Contrast Improved: +{s2-s1:.1f}")

    # ---------- Step 4, 6, 8: Colour Analysis & Equalization ----------
    def process_color(self):
        if self.color_orig_bgr is None: return
        # Step 4: Convert to YCrCb (separate Luminance)
        ycrcb = cv2.cvtColor(self.color_orig_bgr, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)

        # Step 6: Original RGB Histogram
        color_rgb = cv2.cvtColor(self.color_orig_bgr, cv2.COLOR_BGR2RGB)
        hist_r = cv2.calcHist([color_rgb], [0], None, [256], [0,256])
        hist_g = cv2.calcHist([color_rgb], [1], None, [256], [0,256])
        hist_b = cv2.calcHist([color_rgb], [2], None, [256], [0,256])

        # Step 8: Equalize only Y channel to preserve colour
        y_eq = cv2.equalizeHist(y)
        ycrcb_eq = cv2.merge((y_eq, cr, cb))
        self.color_eq_bgr = cv2.cvtColor(ycrcb_eq, cv2.COLOR_YCrCb2BGR)
        color_eq_rgb = cv2.cvtColor(self.color_eq_bgr, cv2.COLOR_BGR2RGB)

        hist_r_eq = cv2.calcHist([color_eq_rgb], [0], None, [256], [0,256])
        hist_g_eq = cv2.calcHist([color_eq_rgb], [1], None, [256], [0,256])
        hist_b_eq = cv2.calcHist([color_eq_rgb], [2], None, [256], [0,256])

        # Display
        self.display_image(self.lbl_color_orig, self.color_orig_bgr, is_gray=False)
        self.display_image(self.lbl_color_eq, self.color_eq_bgr, is_gray=False)

        # Plot RGB Histograms
        self.plot_color_hist(self.ax_color_orig, hist_r, hist_g, hist_b, "Original")
        self.canvas_color_orig.draw()
        self.plot_color_hist(self.ax_color_eq, hist_r_eq, hist_g_eq, hist_b_eq, "Enhanced")
        self.canvas_color_eq.draw()
        self.update_all_color(hist_r, hist_g, hist_b, hist_r_eq, hist_g_eq, hist_b_eq)

        m1, s1 = np.mean(y), np.std(y)
        m2, s2 = np.mean(y_eq), np.std(y_eq)
        self.status_text.config(text=f"COLOUR METRICS (Y-Luminance) -> Original: Mean={m1:.1f} Contrast={s1:.1f} | Equalized: Mean={m2:.1f} Contrast={s2:.1f} | Contrast Improved: +{s2-s1:.1f}")

    def update_all_gray(self):
        if self.gray_orig is None or self.gray_eq is None:
            return
        hist_orig = cv2.calcHist([self.gray_orig], [0], None, [256], [0, 256])
        hist_eq = cv2.calcHist([self.gray_eq], [0], None, [256], [0, 256])
        self.display_image(self.lbl_all_gray_orig, self.gray_orig, is_gray=True, size=(300, 260))
        self.display_image(self.lbl_all_gray_eq, self.gray_eq, is_gray=True, size=(300, 260))
        self.plot_gray_hist(self.ax_all_gray_orig, hist_orig, "dimgray", "Original")
        self.plot_gray_hist(self.ax_all_gray_eq, hist_eq, "steelblue", "Equalized")
        self.canvas_all_gray_orig.draw()
        self.canvas_all_gray_eq.draw()

    def update_all_color(self, hist_r, hist_g, hist_b, hist_r_eq, hist_g_eq, hist_b_eq):
        if self.color_orig_bgr is None or self.color_eq_bgr is None:
            return
        self.display_image(self.lbl_all_color_orig, self.color_orig_bgr, is_gray=False, size=(300, 260))
        self.display_image(self.lbl_all_color_eq, self.color_eq_bgr, is_gray=False, size=(300, 260))
        self.plot_color_hist(self.ax_all_color_orig, hist_r, hist_g, hist_b, "Original")
        self.plot_color_hist(self.ax_all_color_eq, hist_r_eq, hist_g_eq, hist_b_eq, "Enhanced")
        self.canvas_all_color_orig.draw()
        self.canvas_all_color_eq.draw()

    # ---------- Helper Functions ----------
    def display_image(self, label, cv_img, is_gray=False, size=(380, 380)):
        h, w = cv_img.shape[:2]
        scale = min(size[0]/w, size[1]/h)
        nw, nh = int(w*scale), int(h*scale)
        resized = cv2.resize(cv_img, (nw, nh), interpolation=cv2.INTER_AREA)

        if is_gray:
            pil_img = Image.fromarray(resized)
        else:
            rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb)

        photo = ImageTk.PhotoImage(pil_img)
        label.config(image=photo, text="")
        label.image = photo # keep reference

    def plot_gray_hist(self, ax, hist, color, title):
        ax.clear()
        ax.fill_between(range(256), hist.ravel(), color=color, alpha=0.7)
        ax.set_title(f"{title} Grayscale Histogram", fontsize=9)
        ax.set_xlim([0,255])
        ax.set_xlabel("Pixel Intensity (0-255)", fontsize=8)
        ax.set_ylabel("Frequency", fontsize=8)
        ax.grid(alpha=0.3)

    def plot_color_hist(self, ax, hr, hg, hb, title):
        ax.clear()
        ax.plot(hr, color='red', label='R', linewidth=1.2)
        ax.plot(hg, color='green', label='G', linewidth=1.2)
        ax.plot(hb, color='blue', label='B', linewidth=1.2)
        ax.set_title(f"{title} RGB Histogram", fontsize=9)
        ax.set_xlim([0,255])
        ax.legend(fontsize=7)
        ax.grid(alpha=0.3)

    def save_result(self):
        if self.gray_eq is None and self.color_eq_bgr is None:
            messagebox.showwarning("Warning", "No enhanced image to save. Upload an image first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if not path: return
        # Save current tab's image
        current = self.notebook.index(self.notebook.select())
        if current == 0:
            base, _ = os.path.splitext(path)
            if self.gray_eq is not None:
                cv2.imwrite(base + "_gray_equalized.png", self.gray_eq)
            if self.color_eq_bgr is None:
                messagebox.showinfo("Saved", f"Enhanced grayscale image saved to:\n{base}_gray_equalized.png")
                return
            cv2.imwrite(base + "_color_equalized.png", self.color_eq_bgr)
            messagebox.showinfo("Saved", f"Enhanced images saved as:\n{base}_gray_equalized.png\n{base}_color_equalized.png")
        elif current == 1 and self.gray_eq is not None:
            cv2.imwrite(path, self.gray_eq)
            messagebox.showinfo("Saved", f"Enhanced image saved to:\n{path}")
        elif current == 2 and self.color_eq_bgr is not None:
            cv2.imwrite(path, self.color_eq_bgr)
            messagebox.showinfo("Saved", f"Enhanced image saved to:\n{path}")

    def clear_all(self):
        self.gray_orig = self.gray_eq = self.color_orig_bgr = self.color_eq_bgr = None
        self.info_label.config(text="Cleared. Upload a new image.")
        self.status_text.config(text="Metrics will appear here after upload")
        self.lbl_all_gray_orig.config(image="", text="Original Grayscale\n[Upload Image]")
        self.lbl_all_gray_eq.config(image="", text="Equalized Grayscale\n[Enhanced]")
        self.lbl_all_color_orig.config(image="", text="Original Colour\n[Upload Image]")
        self.lbl_all_color_eq.config(image="", text="Equalized Colour\n[Enhanced]")

if __name__ == "__main__":
    root = tk.Tk()
    app = MedicalImageApp(root)
    root.mainloop()