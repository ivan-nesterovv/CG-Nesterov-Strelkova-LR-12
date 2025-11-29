import tkinter as tk
from tkinter import ttk, messagebox
import math
import numpy as np

class CurveApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Алгоритмы построения кривых и поверхностей")
        self.root.geometry("1000x700")

        self.control_points = []
        self.du_sabin_points = []
        self.bezier_surface_points = []
        self.current_step = 0
        self.subdivisions = 5
        self.current_method = "Безье"
        self.grid_size = (4, 4)

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        method_frame = ttk.LabelFrame(left_frame, text="Метод построения")
        method_frame.pack(fill=tk.X, pady=(0, 10))

        self.method_var = tk.StringVar(value="Безье")
        methods = [("Поверхность Безье", "Безье"),
                   ("Поверхность Ду-Сабина", "Ду-Сабин")]

        for text, value in methods:
            ttk.Radiobutton(method_frame, text=text, variable=self.method_var,
                            value=value, command=self.method_changed).pack(anchor=tk.W)

        points_frame = ttk.LabelFrame(left_frame, text="Управление точками")
        points_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(points_frame, text="Добавить точку",
                   command=self.add_point_mode).pack(fill=tk.X)
        ttk.Button(points_frame, text="Создать сетку Безье",
                   command=self.create_bezier_grid).pack(fill=tk.X, pady=(5, 0))
        ttk.Button(points_frame, text="Очистить все точки",
                   command=self.clear_points).pack(fill=tk.X, pady=(5, 0))

        grid_frame = ttk.LabelFrame(left_frame, text="Параметры сетки Безье")
        grid_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(grid_frame, text="Строки:").pack(anchor=tk.W)
        self.rows_var = tk.StringVar(value="4")
        ttk.Entry(grid_frame, textvariable=self.rows_var).pack(fill=tk.X)

        ttk.Label(grid_frame, text="Столбцы:").pack(anchor=tk.W, pady=(5, 0))
        self.cols_var = tk.StringVar(value="4")
        ttk.Entry(grid_frame, textvariable=self.cols_var).pack(fill=tk.X)

        params_frame = ttk.LabelFrame(left_frame, text="Параметры построения")
        params_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(params_frame, text="Количество разбиений:").pack(anchor=tk.W)
        self.subdivisions_var = tk.StringVar(value="5")
        subdivisions_entry = ttk.Entry(params_frame, textvariable=self.subdivisions_var)
        subdivisions_entry.pack(fill=tk.X)

        control_frame = ttk.LabelFrame(left_frame, text="Управление построением")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(control_frame, text="Построить полностью",
                   command=self.build_full).pack(fill=tk.X)
        ttk.Button(control_frame, text="Следующий шаг",
                   command=self.next_step).pack(fill=tk.X, pady=(5, 0))
        ttk.Button(control_frame, text="Сбросить шаги",
                   command=self.reset_steps).pack(fill=tk.X, pady=(5, 0))

        display_frame = ttk.LabelFrame(left_frame, text="Отображение")
        display_frame.pack(fill=tk.X)

        self.show_control_var = tk.BooleanVar(value=True)
        self.show_refined_var = tk.BooleanVar(value=True)
        self.show_surface_var = tk.BooleanVar(value=True)

        ttk.Checkbutton(display_frame, text="Точки исходного контрольного полигона",
                        variable=self.show_control_var,
                        command=self.redraw).pack(anchor=tk.W)
        ttk.Checkbutton(display_frame, text="Вершины уточненного контрольного полигона",
                        variable=self.show_refined_var,
                        command=self.redraw).pack(anchor=tk.W)
        ttk.Checkbutton(display_frame, text="Поверхность",
                        variable=self.show_surface_var,
                        command=self.redraw).pack(anchor=tk.W)

        info_frame = ttk.LabelFrame(left_frame, text="Информация")
        info_frame.pack(fill=tk.X, pady=(10, 0))

        self.info_text = tk.Text(info_frame, height=8, width=30)
        self.info_text.pack(fill=tk.BOTH, expand=True)

        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(right_frame, bg="white", width=600, height=600)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<Button-1>", self.canvas_click)
        self.canvas.bind("<Motion>", self.canvas_motion)

        self.update_info()

    def method_changed(self):
        self.current_method = self.method_var.get()
        self.reset_steps()
        self.update_info()

    def add_point_mode(self):
        self.info_text.insert(tk.END, "Режим добавления точек: кликните на холсте\n")
        self.info_text.see(tk.END)

    def create_bezier_grid(self):
        try:
            rows = max(2, min(8, int(self.rows_var.get())))
            cols = max(2, min(8, int(self.cols_var.get())))
            self.grid_size = (rows, cols)
        except ValueError:
            rows, cols = 4, 4
            self.rows_var.set("4")
            self.cols_var.set("4")

        self.control_points = []
        canvas_width = 600
        canvas_height = 600
        margin = 50

        for i in range(rows):
            for j in range(cols):
                x = margin + j * (canvas_width - 2 * margin) / (cols - 1)
                y = margin + i * (canvas_height - 2 * margin) / (rows - 1)
                if i > 0 and i < rows - 1 and j > 0 and j < cols - 1:
                    x += np.random.uniform(-15, 15)
                    y += np.random.uniform(-15, 15)
                self.control_points.append((x, y))

        self.reset_steps()
        self.redraw()
        self.update_info()

    def clear_points(self):
        self.control_points.clear()
        self.du_sabin_points.clear()
        self.bezier_surface_points.clear()
        self.current_step = 0
        self.redraw()
        self.update_info()

    def canvas_click(self, event):
        if len(self.control_points) < 50:
            point = (event.x, event.y)
            self.control_points.append(point)
            self.reset_steps()
            self.redraw()
            self.update_info()

    def canvas_motion(self, event):
        pass

    def update_info(self):
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, f"Метод: {self.current_method}\n")
        self.info_text.insert(tk.END, f"Точек: {len(self.control_points)}\n")
        self.info_text.insert(tk.END, f"Шаг: {self.current_step}\n")
        self.info_text.insert(tk.END, f"Разбиений: {self.subdivisions}\n")

        if self.current_method == "Безье":
            self.info_text.insert(tk.END, f"Сетка: {self.grid_size[0]}x{self.grid_size[1]}\n")

        self.info_text.insert(tk.END, "\n")

        if self.control_points:
            self.info_text.insert(tk.END, "Точки контроля:\n")
            for i, point in enumerate(self.control_points):
                if i < 10:
                    self.info_text.insert(tk.END, f"{i}: ({point[0]:.1f}, {point[1]:.1f})\n")
                elif i == 10:
                    self.info_text.insert(tk.END, "...\n")
                    break

    def get_subdivisions(self):
        try:
            self.subdivisions = max(1, min(20, int(self.subdivisions_var.get())))
        except ValueError:
            self.subdivisions = 5
            self.subdivisions_var.set("5")

    def build_full(self):
        self.get_subdivisions()
        self.current_step = self.subdivisions
        self.redraw()

    def next_step(self):
        self.get_subdivisions()
        if self.current_step < self.subdivisions:
            self.current_step += 1
        self.redraw()

    def reset_steps(self):
        self.current_step = 0
        self.redraw()

    def bernstein_poly(self, i, n, t):
        from math import comb
        return comb(n, i) * (t ** i) * ((1 - t) ** (n - i))

    def bezier_surface(self, control_points, rows, cols, u, v):
        n = rows - 1
        m = cols - 1
        point = np.array([0.0, 0.0])

        for i in range(rows):
            for j in range(cols):
                bernstein_u = self.bernstein_poly(i, n, u)
                bernstein_v = self.bernstein_poly(j, m, v)
                idx = i * cols + j
                if idx < len(control_points):
                    point += bernstein_u * bernstein_v * np.array(control_points[idx])

        return tuple(point)

    def du_sabin_surface(self, points, iterations):
        if len(points) < 3:
            return points

        current_points = points.copy()

        for _ in range(iterations):
            new_points = []
            n = len(current_points)

            for i in range(n):
                p_prev = np.array(current_points[(i - 1) % n])
                p_curr = np.array(current_points[i])
                p_next = np.array(current_points[(i + 1) % n])

                new_point = 0.25 * p_prev + 0.5 * p_curr + 0.25 * p_next
                new_points.append(tuple(new_point))

            current_points = new_points

        return current_points

    def redraw(self):
        self.canvas.delete("all")

        if not self.control_points:
            return

        if self.show_control_var.get():
            for point in self.control_points:
                x, y = point
                self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="red", outline="red")

            if self.current_method == "Безье" and len(self.control_points) >= 4:
                rows, cols = self.grid_size
                if len(self.control_points) >= rows * cols:
                    for i in range(rows):
                        for j in range(cols - 1):
                            idx1 = i * cols + j
                            idx2 = i * cols + j + 1
                            if idx2 < len(self.control_points):
                                x1, y1 = self.control_points[idx1]
                                x2, y2 = self.control_points[idx2]
                                self.canvas.create_line(x1, y1, x2, y2, fill="red", dash=(2, 2), width=1)

                    for j in range(cols):
                        for i in range(rows - 1):
                            idx1 = i * cols + j
                            idx2 = (i + 1) * cols + j
                            if idx2 < len(self.control_points):
                                x1, y1 = self.control_points[idx1]
                                x2, y2 = self.control_points[idx2]
                                self.canvas.create_line(x1, y1, x2, y2, fill="red", dash=(2, 2), width=1)
            else:
                n = len(self.control_points)
                for i in range(n):
                    x1, y1 = self.control_points[i]
                    x2, y2 = self.control_points[(i + 1) % n]
                    self.canvas.create_line(x1, y1, x2, y2, fill="red", dash=(2, 2), width=2)

        if self.current_method == "Безье" and len(self.control_points) >= 4:
            self.draw_bezier_surface()
        elif self.current_method == "Ду-Сабин" and len(self.control_points) >= 3:
            self.draw_du_sabin()

    def draw_bezier_surface(self):
        if self.current_step == 0:
            return

        rows, cols = self.grid_size
        if len(self.control_points) < rows * cols:
            return

        resolution = min(20, 5 + self.current_step * 3)

        surface_points = []
        for i in range(resolution):
            u = i / (resolution - 1)
            row_points = []
            for j in range(resolution):
                v = j / (resolution - 1)
                point = self.bezier_surface(self.control_points, rows, cols, u, v)
                row_points.append(point)
            surface_points.append(row_points)

        if self.show_surface_var.get():
            for i in range(resolution):
                for j in range(resolution - 1):
                    x1, y1 = surface_points[i][j]
                    x2, y2 = surface_points[i][j + 1]
                    self.canvas.create_line(x1, y1, x2, y2, fill="blue", width=1)

            for j in range(resolution):
                for i in range(resolution - 1):
                    x1, y1 = surface_points[i][j]
                    x2, y2 = surface_points[i + 1][j]
                    self.canvas.create_line(x1, y1, x2, y2, fill="blue", width=1)

        if self.show_refined_var.get():
            for i in range(resolution):
                for j in range(resolution):
                    x, y = surface_points[i][j]
                    self.canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill="green", outline="green")

    def draw_du_sabin(self):
        if self.current_step == 0:
            return

        du_sabin_surface = self.du_sabin_surface(self.control_points, self.current_step)

        n = len(du_sabin_surface)
        for i in range(n):
            x1, y1 = du_sabin_surface[i]
            x2, y2 = du_sabin_surface[(i + 1) % n]
            self.canvas.create_line(x1, y1, x2, y2, fill="blue", width=2)

        if self.show_refined_var.get():
            for point in du_sabin_surface:
                x, y = point
                self.canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill="green", outline="green")

def main():
    root = tk.Tk()
    app = CurveApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()