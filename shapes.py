# Required libraries for GUI and math
import tkinter as tk
from tkinter import ttk, messagebox
import math

# Main application class for geometry transformations
class GeometryApp:
    # Initialize application and setup user interface
    def __init__(self, root):
        self.root = root
        self.root.title("CGIP: Geometry Transformations Start")
        self.root.state('zoomed') # Maximize window start
        
        self.play = []  # Current shape points
        self.last_w = 0
        self.last_h = 0

        # Configure application styles
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TLabelframe", font=("Segoe UI", 10, "bold"))
        style.configure("TLabelframe.Label", foreground="#333")

        # Setup drawing canvas
        self.canvas = tk.Canvas(root, bg="white", highlightthickness=0)
        self.canvas.pack(pady=15, padx=15, fill="both", expand=True)
        
        # Bind resize event
        self.canvas.bind("<Configure>", self.on_resize)

        # Controls
        # Setup control panel for shapes and transformations
        ctrl = ttk.Frame(root, padding=10)
        ctrl.pack(fill="x", side="bottom")

        # Shapes
        lf_shapes = ttk.LabelFrame(ctrl, text="  Shapes  ", padding=10)
        lf_shapes.pack(side="left", padx=10, fill="y")
        for text, cmd in [("Triangle", self.draw_triangle), ("Square", self.draw_square), ("Rectangle", self.draw_rectangle), ("Clear", self.clear)]:
            ttk.Button(lf_shapes, text=text, command=cmd).pack(side="top", pady=2, fill="x")

        # Transforms
        lf_trans = ttk.LabelFrame(ctrl, text="  Transformations  ", padding=10)
        lf_trans.pack(side="left", padx=10, fill="both", expand=True)
        
        # Grid layout for transforms
        # Translate
        ttk.Label(lf_trans, text="Translate (dx, dy):").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.tx = self.create_entry(lf_trans, 0, 1)
        self.ty = self.create_entry(lf_trans, 0, 2)
        ttk.Button(lf_trans, text="Apply", command=self.apply_trans).grid(row=0, column=3, padx=5)

        # Scale
        ttk.Label(lf_trans, text="Scale (sx, sy):").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.sx = self.create_entry(lf_trans, 1, 1)
        self.sy = self.create_entry(lf_trans, 1, 2)
        ttk.Button(lf_trans, text="Apply", command=self.apply_scale).grid(row=1, column=3, padx=5)

        # Rotate
        ttk.Label(lf_trans, text="Rotate (angle):").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.angle = self.create_entry(lf_trans, 2, 1, width=12, colspan=2)
        ttk.Button(lf_trans, text="Apply", command=self.apply_rot).grid(row=2, column=3, padx=5)

    # Helper method to create entry fields
    def create_entry(self, parent, r, c, width=5, colspan=1):
        e = ttk.Entry(parent, width=width, justify="center")
        e.grid(row=r, column=c, padx=2, columnspan=colspan)
        return e

    # DDA algorithm for line drawing
    def dda(self, x1, y1, x2, y2):
        step = max(abs(x2 - x1), abs(y2 - y1))
        if step == 0: return
        dx, dy = (x2 - x1) / step, (y2 - y1) / step
        x, y = x1, y1
        for _ in range(int(step) + 1):
            self.canvas.create_oval(x, y, x+1, y+1, outline="black", fill="black") # smoother pixel
            x, y = x + dx, y + dy

    # Draw grid lines and axes for spatial reference
    def draw_grid(self):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        self.canvas.delete("grid") 
        
        for i in range(0, w, 50):
            self.canvas.create_line(i, 0, i, h, fill="#f0f0f0", tag="grid")
        for i in range(0, h, 50):
            self.canvas.create_line(0, i, w, i, fill="#f0f0f0", tag="grid")
        # Axes
        self.canvas.create_line(w//2, 0, w//2, h, fill="#ccc", tag="grid")
        self.canvas.create_line(0, h//2, w, h//2, fill="#ccc", tag="grid")

    # Refresh canvas and display current shape
    def draw(self):
        self.canvas.delete("all")
        self.draw_grid()
        if not self.play: return
        for i in range(len(self.play)):
            p1, p2 = self.play[i], self.play[(i + 1) % len(self.play)]
            self.dda(p1[0], p1[1], p2[0], p2[1])

    # Calculate coordinates for screen center
    def get_screen_center(self):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 2 or h < 2: w, h = 800, 450
        return w // 2, h // 2

    # Handle window resize and maintain shape centering
    def on_resize(self, event):
        w, h = event.width, event.height
        
        # Only adjust if valid change and not initial setup
        if w < 2 or h < 2: return
        
        if self.last_w > 0 and self.last_h > 0 and self.play:
            dx = (w - self.last_w) / 2
            dy = (h - self.last_h) / 2
            self.play = [[x + dx, y + dy] for x, y in self.play]
            
        self.last_w = w
        self.last_h = h
        self.draw()

    # Generate points for a triangle shape
    def draw_triangle(self):
        cx, cy = self.get_screen_center()
        self.set_shape([[cx, cy - 50], [cx - 50, cy + 50], [cx + 50, cy + 50]])

    # Generate points for a square shape
    def draw_square(self):
        cx, cy = self.get_screen_center()
        self.set_shape([[cx - 50, cy - 50], [cx + 50, cy - 50], [cx + 50, cy + 50], [cx - 50, cy + 50]])

    # Generate points for a rectangle shape
    def draw_rectangle(self):
        cx, cy = self.get_screen_center()
        self.set_shape([[cx - 75, cy - 40], [cx + 75, cy - 40], [cx + 75, cy + 40], [cx - 75, cy + 40]])

    # Set current shape points and redraw
    def set_shape(self, p):  self.play = p; self.draw()
    # Clear current shape and refresh canvas
    def clear(self):         self.play = []; self.draw()

    # Calculate centroid of current shape
    def get_c(self):
        return sum(p[0] for p in self.play)/len(self.play), sum(p[1] for p in self.play)/len(self.play)

    # Apply translation transformation
    def apply_trans(self):
        try: dx, dy = float(self.tx.get()), float(self.ty.get())
        except: return
        self.play = [[x + dx, y + dy] for x, y in self.play]
        self.draw()

    # Apply scaling transformation relative to centroid
    def apply_scale(self):
        try: 
            sx, sy = float(self.sx.get()), float(self.sy.get())
            cx, cy = self.get_c()
        except: return
        self.play = [[(x-cx)*sx + cx, (y-cy)*sy + cy] for x,y in self.play]
        self.draw()

    # Apply rotation transformation around centroid
    def apply_rot(self):
        try: 
            rad = math.radians(float(self.angle.get()))
            cx, cy = self.get_c()
            c, s = math.cos(rad), math.sin(rad)
        except: return
        self.play = [[(x-cx)*c - (y-cy)*s + cx, (x-cx)*s + (y-cy)*c + cy] for x,y in self.play]
        self.draw()

# Entry point for the application
if __name__ == "__main__":
    root = tk.Tk()
    GeometryApp(root)
    root.mainloop()
