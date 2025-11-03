import tkinter as tk
from tkinter import filedialog, messagebox
import math
import os


class ImageTransformer:
    def __init__(self, root):
        self.root = root
        self.root.title("Геометрические преобразования")
        self.root.geometry("1550x700")

        self.original_image = None
        self.transformed_image = None
        self.affine_result = None
        self.restored_image = None

        self.create_widgets()

    def create_widgets(self):
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=10)

        tk.Button(control_frame, text="Загрузить BMP", command=self.load_image).pack(side=tk.LEFT, padx=15)
        tk.Button(control_frame, text="Аффинное преобразование", command=self.apply_affine).pack(side=tk.LEFT, padx=15)
        tk.Button(control_frame, text="Восстановить", command=self.restore_affine).pack(side=tk.LEFT, padx=15)
        tk.Button(control_frame, text="Функциональное преобразование", command=self.apply_functional).pack(side=tk.LEFT,
                                                                                                           padx=15)
        param_frame = tk.Frame(self.root)
        param_frame.pack(pady=5)

        tk.Label(param_frame, text="Угол поворота (градусы):").pack(side=tk.LEFT)
        self.angle_var = tk.StringVar(value="45")
        tk.Entry(param_frame, textvariable=self.angle_var, width=10).pack(side=tk.LEFT, padx=5)

        image_frame = tk.Frame(self.root)
        image_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        tk.Label(image_frame, text="Исходное изображение").grid(row=0, column=0)
        self.original_canvas = tk.Canvas(image_frame, width=350, height=350, bg="white")
        self.original_canvas.grid(row=1, column=0, padx=15, pady=5)

        tk.Label(image_frame, text="Аффинное преобразование").grid(row=0, column=1)
        self.affine_canvas = tk.Canvas(image_frame, width=350, height=350, bg="white")
        self.affine_canvas.grid(row=1, column=1, padx=15, pady=5)

        tk.Label(image_frame, text="Восстановленное").grid(row=0, column=2)
        self.restored_canvas = tk.Canvas(image_frame, width=350, height=350, bg="white")
        self.restored_canvas.grid(row=1, column=2, padx=15, pady=5)

        tk.Label(image_frame, text="Функциональное преобразование").grid(row=0, column=3)
        self.functional_canvas = tk.Canvas(image_frame, width=350, height=350, bg="white")
        self.functional_canvas.grid(row=1, column=3, padx=15, pady=5)

        save_frame = tk.Frame(self.root)
        save_frame.pack(pady=10)

        tk.Button(save_frame, text="Сохранить аффинное",
                  command=lambda: self.save_image(self.affine_result)).pack(side=tk.LEFT, padx=5)
        tk.Button(save_frame, text="Сохранить функциональное",
                  command=lambda: self.save_image(self.transformed_image)).pack(side=tk.LEFT, padx=5)

    def load_image(self):
        filename = filedialog.askopenfilename(filetypes=[("BMP files", "*.bmp")])
        if filename:
            try:
                self.original_image = self.read_bmp(filename)
                self.display_image(self.original_image, self.original_canvas)
                messagebox.showinfo("Успех", "Изображение загружено")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить изображение: {str(e)}")

    def read_bmp(self, filename):
        with open(filename, 'rb') as f:
            header = f.read(54)

            if header[0:2] != b'BM':
                raise ValueError("Не BMP файл")

            width = int.from_bytes(header[18:22], 'little')
            height = int.from_bytes(header[22:26], 'little')
            bits_per_pixel = int.from_bytes(header[28:30], 'little')

            if bits_per_pixel != 24:
                raise ValueError("Поддерживаются только 24-битные BMP")

            row_size = (width * 3 + 3) & ~3

            pixels = []
            f.seek(54)

            for row_idx in range(height - 1, -1, -1):
                row = []
                f.seek(54 + row_idx * row_size)
                for x in range(width):
                    b = f.read(1)[0]
                    g = f.read(1)[0]
                    r = f.read(1)[0]
                    row.append((r, g, b))
                pixels.append(row)

            return {
                'width': width,
                'height': height,
                'pixels': pixels
            }

    def create_empty_image(self, width, height, background=(255, 255, 255)):
        pixels = []
        for y in range(height):
            row = []
            for x in range(width):
                row.append(background)
            pixels.append(row)
        return {
            'width': width,
            'height': height,
            'pixels': pixels
        }

    def apply_affine(self):
        """Афинные преобразования"""
        if not self.original_image:
            messagebox.showerror("Ошибка", "Сначала загрузите изображение")
            return

        try:
            angle = float(self.angle_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректный угол")
            return

        phi = math.radians(angle)
        cos_phi = math.cos(phi)
        sin_phi = math.sin(phi)

        w = self.original_image['width']
        h = self.original_image['height']

        new_w = int(math.ceil(abs(w * cos_phi) + abs(h * sin_phi)))
        new_h = int(math.ceil(abs(w * sin_phi) + abs(h * cos_phi)))

        self.affine_result = self.create_empty_image(new_w, new_h, background=(255, 255, 255))

        cx_src = (w - 1) / 2.0
        cy_src = (h - 1) / 2.0
        cx_dst = (new_w - 1) / 2.0
        cy_dst = (new_h - 1) / 2.0

        for y_dst in range(new_h):
            for x_dst in range(new_w):
                x2 = x_dst - cx_dst
                y2 = y_dst - cy_dst

                x1 = -x2
                y1 = y2

                src_x_rel = x1 * cos_phi + y1 * sin_phi
                src_y_rel = -x1 * sin_phi + y1 * cos_phi

                src_x = src_x_rel + cx_src
                src_y = src_y_rel + cy_src

                if 0 <= src_x < w - 1 and 0 <= src_y < h - 1:
                    x0 = int(math.floor(src_x))
                    y0 = int(math.floor(src_y))
                    dx = src_x - x0
                    dy = src_y - y0

                    c00 = self.original_image['pixels'][y0][x0]
                    c10 = self.original_image['pixels'][y0][x0 + 1]
                    c01 = self.original_image['pixels'][y0 + 1][x0]
                    c11 = self.original_image['pixels'][y0 + 1][x0 + 1]

                    r = (c00[0] * (1 - dx) * (1 - dy) + c10[0] * dx * (1 - dy) +
                         c01[0] * (1 - dx) * dy + c11[0] * dx * dy)
                    g = (c00[1] * (1 - dx) * (1 - dy) + c10[1] * dx * (1 - dy) +
                         c01[1] * (1 - dx) * dy + c11[1] * dx * dy)
                    b = (c00[2] * (1 - dx) * (1 - dy) + c10[2] * dx * (1 - dy) +
                         c01[2] * (1 - dx) * dy + c11[2] * dx * dy)

                    self.affine_result['pixels'][y_dst][x_dst] = (int(round(r)), int(round(g)), int(round(b)))
                else:
                    pass

        self.display_image(self.affine_result, self.affine_canvas)
        messagebox.showinfo("Успех", "Аффинное преобразование применено")

    def restore_affine(self):
        """Восстановление после афинных преобразований"""
        if not self.affine_result:
            messagebox.showerror("Ошибка", "Сначала примените аффинное преобразование")
            return

        try:
            angle = float(self.angle_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректный угол")
            return

        phi = math.radians(angle)
        cos_phi = math.cos(phi)
        sin_phi = math.sin(phi)

        w = self.original_image['width']
        h = self.original_image['height']

        src_w = self.affine_result['width']
        src_h = self.affine_result['height']

        self.restored_image = self.create_empty_image(w, h, background=(255, 255, 255))

        cx_dst = (w - 1) / 2.0
        cy_dst = (h - 1) / 2.0
        cx_src = (src_w - 1) / 2.0
        cy_src = (src_h - 1) / 2.0

        for y_dst in range(h):
            for x_dst in range(w):
                x_src_rel = x_dst - cx_dst
                y_src_rel = y_dst - cy_dst

                x1 = x_src_rel * cos_phi - y_src_rel * sin_phi
                y1 = x_src_rel * sin_phi + y_src_rel * cos_phi

                x2 = -x1
                y2 = y1

                x_aff = x2 + cx_src
                y_aff = y2 + cy_src

                if 0 <= x_aff < src_w - 1 and 0 <= y_aff < src_h - 1:
                    x0 = int(math.floor(x_aff))
                    y0 = int(math.floor(y_aff))
                    dx = x_aff - x0
                    dy = y_aff - y0

                    c00 = self.affine_result['pixels'][y0][x0]
                    c10 = self.affine_result['pixels'][y0][x0 + 1]
                    c01 = self.affine_result['pixels'][y0 + 1][x0]
                    c11 = self.affine_result['pixels'][y0 + 1][x0 + 1]

                    r = (c00[0] * (1 - dx) * (1 - dy) + c10[0] * dx * (1 - dy) +
                         c01[0] * (1 - dx) * dy + c11[0] * dx * dy)
                    g = (c00[1] * (1 - dx) * (1 - dy) + c10[1] * dx * (1 - dy) +
                         c01[1] * (1 - dx) * dy + c11[1] * dx * dy)
                    b = (c00[2] * (1 - dx) * (1 - dy) + c10[2] * dx * (1 - dy) +
                         c01[2] * (1 - dx) * dy + c11[2] * dx * dy)

                    self.restored_image['pixels'][y_dst][x_dst] = (int(round(r)), int(round(g)), int(round(b)))
                else:
                    pass

        self.display_image(self.restored_image, self.restored_canvas)
        messagebox.showinfo("Успех", "Изображение восстановлено")

    def apply_functional(self):
        """Функциональное преобразование"""
        if not self.original_image:
            messagebox.showerror("Ошибка", "Сначала загрузите изображение")
            return

        width = self.original_image['width']
        height = self.original_image['height']

        self.transformed_image = self.create_empty_image(350, 350)  # Всегда 350x350!

        for y in range(350):
            for x in range(350):
                try:
                    x_norm = x / 349.0

                    x_orig_norm = x_norm ** 0.6

                    x_orig = int(x_orig_norm * (width - 1))
                    y_orig = int((y / 349.0) * (height - 1))

                    x_orig = max(0, min(width - 1, x_orig))
                    y_orig = max(0, min(height - 1, y_orig))

                    self.transformed_image['pixels'][y][x] = self.original_image['pixels'][y_orig][x_orig]

                except Exception as e:
                    self.transformed_image['pixels'][y][x] = (255, 255, 255)

        self.display_image(self.transformed_image, self.functional_canvas)
        messagebox.showinfo("Успех", "Функциональное преобразование применено")

    def display_image(self, image_data, canvas):
        canvas.delete("all")

        if not image_data:
            return

        width = image_data['width']
        height = image_data['height']
        pixels = image_data['pixels']

        photo = tk.PhotoImage(width=width, height=height)

        for y in range(height):
            for x in range(width):
                r, g, b = pixels[y][x]
                color = f'#{r:02x}{g:02x}{b:02x}'
                photo.put(color, (x, y))

        scale_x = 350 / width
        scale_y = 350 / height
        scale = min(scale_x, scale_y)

        display_width = int(width * scale)
        display_height = int(height * scale)
        offset_x = (350 - display_width) // 2
        offset_y = (350 - display_height) // 2

        scaled_photo = tk.PhotoImage(width=display_width, height=display_height)

        for y in range(display_height):
            for x in range(display_width):
                x_orig = min(int(x / scale), width - 1)
                y_orig = min(int(y / scale), height - 1)
                r, g, b = pixels[y_orig][x_orig]
                color = f'#{r:02x}{g:02x}{b:02x}'
                scaled_photo.put(color, (x, y))

        canvas.create_image(offset_x, offset_y, anchor=tk.NW, image=scaled_photo)
        canvas.image = scaled_photo

    def save_image(self, image_data):
        """Сохранение изображения в PPM format"""
        if not image_data:
            messagebox.showerror("Ошибка", "Нет данных для сохранения")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".ppm",
            filetypes=[("PPM files", "*.ppm"), ("All files", "*.*")]
        )

        if filename:
            try:
                self.write_ppm(image_data, filename)
                messagebox.showinfo("Успех", f"Изображение сохранено как {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить: {str(e)}")

    def write_ppm(self, image_data, filename):
        """Запись PPM файла (P6 format - binary)"""
        with open(filename, 'wb') as f:
            header = f"P6\n{image_data['width']} {image_data['height']}\n255\n"
            f.write(header.encode())

            for y in range(image_data['height']):
                for x in range(image_data['width']):
                    r, g, b = image_data['pixels'][y][x]
                    f.write(bytes([r, g, b]))


def main():
    root = tk.Tk()
    app = ImageTransformer(root)
    root.mainloop()


if __name__ == "__main__":
    main()