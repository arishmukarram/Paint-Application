import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk

class PaintApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tkinter Paint")

        self.color = "black"
        self.brush_size = 5
        self.tool = "brush"

        self.start_x = None
        self.start_y = None

        self.undo_stack = []

        self.create_toolbar()

        self.canvas = tk.Canvas(
            root,
            bg="white",
            width=1000,
            height=650
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.image = Image.new("RGB", (1000, 650), "white")
        self.draw = ImageDraw.Draw(self.image)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.paint)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        self.last_x = None
        self.last_y = None
        self.preview_shape = None

    def create_toolbar(self):
        toolbar = tk.Frame(self.root, padx=5, pady=5)
        toolbar.pack(fill=tk.X)

        tk.Button(
            toolbar,
            text="Brush",
            command=lambda: self.set_tool("brush")
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Eraser",
            command=lambda: self.set_tool("eraser")
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Line",
            command=lambda: self.set_tool("line")
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Rectangle",
            command=lambda: self.set_tool("rectangle")
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Oval",
            command=lambda: self.set_tool("oval")
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Color",
            command=self.choose_color
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Undo",
            command=self.undo
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Clear",
            command=self.clear_canvas
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Open",
            command=self.open_image
        ).pack(side=tk.LEFT)

        tk.Button(
            toolbar,
            text="Save",
            command=self.save_image
        ).pack(side=tk.LEFT)

        self.size_slider = tk.Scale(
            toolbar,
            from_=1,
            to=50,
            orient=tk.HORIZONTAL,
            label="Brush Size"
        )
        self.size_slider.set(5)
        self.size_slider.pack(side=tk.LEFT, padx=10)

        self.status = tk.Label(toolbar, text="Tool: Brush")
        self.status.pack(side=tk.RIGHT)

    def set_tool(self, tool):
        self.tool = tool
        self.status.config(text=f"Tool: {tool.capitalize()}")

    def choose_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.color = color

    def save_state(self):
        self.undo_stack.append(self.image.copy())

        if len(self.undo_stack) > 20:
            self.undo_stack.pop(0)

    def undo(self):
        if not self.undo_stack:
            return

        self.image = self.undo_stack.pop()
        self.draw = ImageDraw.Draw(self.image)

        self.canvas.delete("all")
        self.display_pil_image()

    def display_pil_image(self):
        self.tk_img = ImageTk.PhotoImage(self.image)
        self.canvas.create_image(
            0,
            0,
            image=self.tk_img,
            anchor="nw"
        )

    def on_press(self, event):
        self.save_state()

        self.start_x = event.x
        self.start_y = event.y

        self.last_x = event.x
        self.last_y = event.y

    def paint(self, event):
        size = self.size_slider.get()

        if self.tool == "brush":
            self.canvas.create_line(
                self.last_x,
                self.last_y,
                event.x,
                event.y,
                fill=self.color,
                width=size,
                capstyle=tk.ROUND,
                smooth=True
            )

            self.draw.line(
                [self.last_x, self.last_y, event.x, event.y],
                fill=self.color,
                width=size
            )

            self.last_x = event.x
            self.last_y = event.y

        elif self.tool == "eraser":
            self.canvas.create_line(
                self.last_x,
                self.last_y,
                event.x,
                event.y,
                fill="white",
                width=size
            )

            self.draw.line(
                [self.last_x, self.last_y, event.x, event.y],
                fill="white",
                width=size
            )

            self.last_x = event.x
            self.last_y = event.y

        elif self.tool in ["line", "rectangle", "oval"]:
            if self.preview_shape:
                self.canvas.delete(self.preview_shape)

            if self.tool == "line":
                self.preview_shape = self.canvas.create_line(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    fill=self.color,
                    width=size
                )

            elif self.tool == "rectangle":
                self.preview_shape = self.canvas.create_rectangle(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    outline=self.color,
                    width=size
                )

            elif self.tool == "oval":
                self.preview_shape = self.canvas.create_oval(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    outline=self.color,
                    width=size
                )

    def on_release(self, event):
        size = self.size_slider.get()

        if self.tool == "line":
            self.draw.line(
                [self.start_x, self.start_y, event.x, event.y],
                fill=self.color,
                width=size
            )

        elif self.tool in ["rectangle", "oval"]:
            # FIX: Normalize coordinates so x0 <= x1 and y0 <= y1. 
            # Pillow crashes if the start coordinates are greater than the end coordinates.
            x0 = min(self.start_x, event.x)
            y0 = min(self.start_y, event.y)
            x1 = max(self.start_x, event.x)
            y1 = max(self.start_y, event.y)

            if self.tool == "rectangle":
                self.draw.rectangle(
                    [x0, y0, x1, y1],
                    outline=self.color,
                    width=size
                )

            elif self.tool == "oval":
                self.draw.ellipse(
                    [x0, y0, x1, y1],
                    outline=self.color,
                    width=size
                )

    def clear_canvas(self):
        if messagebox.askyesno(
            "Clear Canvas",
            "Clear everything?"
        ):
            self.save_state()

            self.canvas.delete("all")

            self.image = Image.new(
                "RGB",
                (1000, 650),
                "white"
            )
            self.draw = ImageDraw.Draw(self.image)

    def save_image(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG Files", "*.png"),
                ("JPEG Files", "*.jpg"),
                ("All Files", "*.*")
            ]
        )

        if file_path:
            self.image.save(file_path)

    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Images", "*.png *.jpg *.jpeg *.bmp")
            ]
        )

        if not file_path:
            return

        self.save_state()

        self.image = Image.open(file_path).convert("RGB")
        self.draw = ImageDraw.Draw(self.image)

        self.canvas.delete("all")
        self.display_pil_image()


if __name__ == "__main__":
    root = tk.Tk()
    app = PaintApp(root)
    root.mainloop()