import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk, ImageEnhance, ImageDraw, ImageFont
import numpy as np
import os
import webbrowser
import qrcode


class ASCIIArtGenerator:
    def __init__(self, root):
        self.root = root
        self.current_language = "ru"  # По умолчанию русский

        # Тексты для разных языков
        self.texts = {
            "ru": {
                "title": "🧩 ГЕНЕРАТОР ASCII АРТА",
                "load_image": "📁 ЗАГРУЗИТЬ АВАТАРКУ",
                "no_file": "Файл не выбран",
                "settings": "НАСТРОЙКИ ГЕНЕРАЦИИ:",
                "width": "Ширина ASCII:",
                "contrast": "Контраст:",
                "sharpness": "Резкость:",
                "font_size": "Размер шрифта:",
                "chars": "Символы ASCII:",
                "generate": "🚀 СГЕНЕРИРОВАТЬ ASCII",
                "original": "ОРИГИНАЛЬНОЕ ИЗОБРАЖЕНИЕ:",
                "ascii_art": "ASCII АРТ:",
                "copy": "📋 КОПИРОВАТЬ В БУФЕР",
                "save_txt": "💾 СОХРАНИТЬ TXT",
                "save_img": "🖼️ СОХРАНИТЬ PNG/JPG",
                "preview": "👁️ ПРЕДПРОСМОТР PNG",
                "coffee": "☕ ПОДДЕРЖАТЬ ПРОЕКТ",
                "language": "🌐 English",
                "status_ready": "Готов к работе...",
                "status_loaded": "Загружено: {}",
                "status_generating": "Генерируем ASCII арт...",
                "status_success": "ASCII арт успешно сгенерирован!",
                "status_error": "Ошибка генерации",
                "status_saved_txt": "Текстовый файл сохранен: {}",
                "status_saved_img": "Изображение сохранено: {}",
                "status_copied": "ASCII арт скопирован в буфер обмена!",
                "coffee_title": "Поддержка разработчика",
                "coffee_message": "Если вам нравится эта программа, вы можете поддержать разработчика! Спасибо за вашу поддержку! ❤️",
                "coffee_button": "Перейти на страницу поддержки",
                "qr_message": "Отсканируйте QR-код для поддержки",
                "resolution_settings": "НАСТРОЙКИ РАЗРЕШЕНИЯ:",
                "resolution": "Разрешение:",
                "scale_factor": "Масштаб:",
                "resolution_preset": "Предустановки:",
                "custom_resolution": "Произвольное разрешение",
                "width_px": "Ширина (px):",
                "height_px": "Высота (px):",
                "maintain_ratio": "Сохранять пропорции"
            },
            "en": {
                "title": "🧩 ASCII ART GENERATOR",
                "load_image": "📁 LOAD AVATAR",
                "no_file": "No file selected",
                "settings": "GENERATION SETTINGS:",
                "width": "ASCII Width:",
                "contrast": "Contrast:",
                "sharpness": "Sharpness:",
                "font_size": "Font Size:",
                "chars": "ASCII Characters:",
                "generate": "🚀 GENERATE ASCII",
                "original": "ORIGINAL IMAGE:",
                "ascii_art": "ASCII ART:",
                "copy": "📋 COPY TO CLIPBOARD",
                "save_txt": "💾 SAVE TXT",
                "save_img": "🖼️ SAVE PNG/JPG",
                "preview": "👁️ PREVIEW PNG",
                "coffee": "☕ SUPPORT PROJECT",
                "language": "🌐 Русский",
                "status_ready": "Ready to work...",
                "status_loaded": "Loaded: {}",
                "status_generating": "Generating ASCII art...",
                "status_success": "ASCII art successfully generated!",
                "status_error": "Generation error",
                "status_saved_txt": "Text file saved: {}",
                "status_saved_img": "Image saved: {}",
                "status_copied": "ASCII art copied to clipboard!",
                "coffee_title": "Support the Developer",
                "coffee_message": "If you like this program, you can support the developer! Thank you for your support! ❤️",
                "coffee_button": "Go to Support Page",
                "qr_message": "Scan QR code to support",
                "resolution_settings": "RESOLUTION SETTINGS:",
                "resolution": "Resolution:",
                "scale_factor": "Scale Factor:",
                "resolution_preset": "Presets:",
                "custom_resolution": "Custom Resolution",
                "width_px": "Width (px):",
                "height_px": "Height (px):",
                "maintain_ratio": "Maintain aspect ratio"
            }
        }

        # Ваша ссылка для поддержки
        self.support_url = "https://dalink.to/elys_cc"

        self.root.title("ASCII Art Generator" if self.current_language == "en" else "Генератор ASCII Арта")
        self.root.geometry("1400x950")
        self.root.configure(bg='#0a2f0a')

        # Переменные
        self.image_path = None
        self.preview_image = None
        self.ascii_art = None
        self.ascii_image = None

        # Настройки разрешения
        self.resolution_presets = {
            "SD (640x480)": (640, 480),
            "HD (1280x720)": (1280, 720),
            "Full HD (1920x1080)": (1920, 1080),
            "2K (2560x1440)": (2560, 1440),
            "4K (3840x2160)": (3840, 2160),
            "Instagram Post (1080x1080)": (1080, 1080),
            "Instagram Story (1080x1920)": (1080, 1920),
            "Twitter Post (1200x675)": (1200, 675),
            "Facebook Post (1200x630)": (1200, 630)
        }

        # Создаем главный скроллбар
        self.main_canvas = tk.Canvas(self.root, bg='#0a2f0a', highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.main_canvas.yview)
        self.scrollable_frame = ttk.Frame(self.main_canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
        )

        self.main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.main_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.main_canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Привязываем прокрутку колесиком мыши
        self.bind_mouse_scroll()

        # Настройка стиля
        self.setup_styles()
        self.create_widgets()

    def bind_mouse_scroll(self):
        """Привязка прокрутки колесиком мыши ко всем элементам"""
        # Прокрутка для главного canvas
        self.main_canvas.bind("<MouseWheel>", self.on_main_scroll)
        self.main_canvas.bind("<Button-4>", self.on_main_scroll)  # Linux
        self.main_canvas.bind("<Button-5>", self.on_main_scroll)  # Linux

        # Прокрутка для всех дочерних виджетов
        def bind_recursive(widget):
            widget.bind("<MouseWheel>", self.on_main_scroll)
            widget.bind("<Button-4>", self.on_main_scroll)
            widget.bind("<Button-5>", self.on_main_scroll)
            for child in widget.winfo_children():
                bind_recursive(child)

        bind_recursive(self.scrollable_frame)

    def on_main_scroll(self, event):
        """Обработка прокрутки колесиком мыши для всего GUI"""
        if event.delta > 0 or event.num == 4:
            self.main_canvas.yview_scroll(-1, "units")
        else:
            self.main_canvas.yview_scroll(1, "units")
        return "break"

    def setup_styles(self):
        """Настройка стилей для темно-зеленой тематики"""
        style = ttk.Style()

        # Цветовая схема
        self.colors = {
            'bg_dark': '#0a2f0a',
            'bg_medium': '#1a4f1a',
            'bg_light': '#2a6f2a',
            'accent': '#4CAF50',
            'accent_hover': '#45a049',
            'text': '#ffffff',
            'text_light': '#e0f0e0',
            'text_dark': '#a0c0a0',
            'button_bg': '#4CAF50',
            'button_fg': '#ffffff',
            'coffee_bg': '#FF6B35',  # Оранжевый для кнопки поддержки
            'coffee_hover': '#E55A2B'
        }

        # Настройка стилей для ttk
        style.configure('TFrame', background=self.colors['bg_dark'])
        style.configure('TLabel', background=self.colors['bg_dark'], foreground=self.colors['text_light'],
                        font=('Arial', 10))
        style.configure('TButton',
                        background=self.colors['button_bg'],
                        foreground=self.colors['button_fg'],
                        borderwidth=2,
                        relief='raised',
                        font=('Arial', 10, 'bold'))
        style.map('TButton',
                  background=[('active', self.colors['accent_hover']),
                              ('pressed', self.colors['bg_light'])])

        style.configure('Title.TLabel',
                        font=('Arial', 18, 'bold'),
                        foreground=self.colors['accent'],
                        background=self.colors['bg_dark'])

        style.configure('Custom.TButton',
                        font=('Arial', 11, 'bold'),
                        padding=(25, 12),
                        background=self.colors['button_bg'],
                        foreground=self.colors['button_fg'])

        style.map('Custom.TButton',
                  background=[('active', self.colors['accent_hover']),
                              ('pressed', self.colors['bg_light'])])

    def create_custom_button(self, parent, text, command, width=20, coffee=False):
        """Создание кастомной кнопки с улучшенной видимостью"""
        bg_color = self.colors['coffee_bg'] if coffee else self.colors['button_bg']
        hover_color = self.colors['coffee_hover'] if coffee else self.colors['accent_hover']

        btn = tk.Button(parent,
                        text=text,
                        command=command,
                        bg=bg_color,
                        fg=self.colors['button_fg'],
                        font=('Arial', 11, 'bold'),
                        borderwidth=3,
                        relief='raised',
                        padx=20,
                        pady=10,
                        width=width,
                        cursor='hand2')
        btn.bind('<Enter>', lambda e: btn.configure(bg=hover_color))
        btn.bind('<Leave>', lambda e: btn.configure(bg=bg_color))
        return btn

    def create_widgets(self):
        """Создание интерфейса"""
        # Главный контейнер
        main_frame = ttk.Frame(self.scrollable_frame, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель с заголовком и кнопками языка/поддержки
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        # Заголовок
        self.title_label = ttk.Label(header_frame, text=self.texts[self.current_language]["title"],
                                     style='Title.TLabel')
        self.title_label.pack(side=tk.LEFT)

        # Правая часть с кнопками языка и поддержки
        header_buttons_frame = ttk.Frame(header_frame)
        header_buttons_frame.pack(side=tk.RIGHT)

        # Кнопка смены языка
        self.language_btn = self.create_custom_button(header_buttons_frame,
                                                      self.texts[self.current_language]["language"],
                                                      self.toggle_language, width=15)
        self.language_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # Кнопка поддержки
        self.coffee_btn = self.create_custom_button(header_buttons_frame,
                                                    self.texts[self.current_language]["coffee"],
                                                    self.show_coffee_dialog, width=18, coffee=True)
        self.coffee_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # Фрейм для загрузки изображения
        upload_frame = ttk.Frame(main_frame)
        upload_frame.pack(fill=tk.X, pady=15)

        self.upload_btn = self.create_custom_button(upload_frame,
                                                    self.texts[self.current_language]["load_image"],
                                                    self.load_image)
        self.upload_btn.pack(side=tk.LEFT, padx=(0, 15))

        self.file_label = tk.Label(upload_frame,
                                   text=self.texts[self.current_language]["no_file"],
                                   bg=self.colors['bg_dark'],
                                   fg=self.colors['accent'],
                                   font=('Arial', 11, 'bold'),
                                   padx=10,
                                   pady=5)
        self.file_label.pack(side=tk.LEFT)

        # Фрейм для настроек генерации
        settings_frame = ttk.Frame(main_frame)
        settings_frame.pack(fill=tk.X, pady=15)

        # Надписи настроек с улучшенной видимостью
        self.settings_label = tk.Label(settings_frame,
                                       text=self.texts[self.current_language]["settings"],
                                       bg=self.colors['bg_dark'],
                                       fg=self.colors['accent'],
                                       font=('Arial', 12, 'bold'))
        self.settings_label.pack(anchor=tk.W, pady=(0, 10))

        # Суб-фрейм для элементов управления
        controls_subframe = ttk.Frame(settings_frame)
        controls_subframe.pack(fill=tk.X)

        # Ширина
        width_frame = ttk.Frame(controls_subframe)
        width_frame.pack(side=tk.LEFT, padx=(0, 20))

        self.width_label = tk.Label(width_frame,
                                    text=self.texts[self.current_language]["width"],
                                    bg=self.colors['bg_dark'],
                                    fg=self.colors['text_light'],
                                    font=('Arial', 10, 'bold'))
        self.width_label.pack(anchor=tk.W)

        self.width_var = tk.StringVar(value="120")
        self.width_entry = tk.Entry(width_frame,
                                    textvariable=self.width_var,
                                    width=8,
                                    bg='#ffffff',
                                    fg='#000000',
                                    font=('Arial', 10),
                                    justify='center',
                                    relief='solid',
                                    bd=2)
        self.width_entry.pack(pady=(5, 0))

        # Контраст
        contrast_frame = ttk.Frame(controls_subframe)
        contrast_frame.pack(side=tk.LEFT, padx=(0, 20))

        self.contrast_label = tk.Label(contrast_frame,
                                       text=self.texts[self.current_language]["contrast"],
                                       bg=self.colors['bg_dark'],
                                       fg=self.colors['text_light'],
                                       font=('Arial', 10, 'bold'))
        self.contrast_label.pack(anchor=tk.W)

        self.contrast_var = tk.StringVar(value="2.0")
        self.contrast_scale = tk.Scale(contrast_frame,
                                       from_=0.5,
                                       to=4.0,
                                       resolution=0.1,
                                       orient=tk.HORIZONTAL,
                                       variable=self.contrast_var,
                                       bg=self.colors['bg_dark'],
                                       fg=self.colors['text_light'],
                                       highlightbackground=self.colors['bg_dark'],
                                       length=100)
        self.contrast_scale.pack(pady=(5, 0))

        # Резкость
        sharpness_frame = ttk.Frame(controls_subframe)
        sharpness_frame.pack(side=tk.LEFT, padx=(0, 20))

        self.sharpness_label = tk.Label(sharpness_frame,
                                        text=self.texts[self.current_language]["sharpness"],
                                        bg=self.colors['bg_dark'],
                                        fg=self.colors['text_light'],
                                        font=('Arial', 10, 'bold'))
        self.sharpness_label.pack(anchor=tk.W)

        self.sharpness_var = tk.StringVar(value="2.0")
        self.sharpness_scale = tk.Scale(sharpness_frame,
                                        from_=0.5,
                                        to=4.0,
                                        resolution=0.1,
                                        orient=tk.HORIZONTAL,
                                        variable=self.sharpness_var,
                                        bg=self.colors['bg_dark'],
                                        fg=self.colors['text_light'],
                                        highlightbackground=self.colors['bg_dark'],
                                        length=100)
        self.sharpness_scale.pack(pady=(5, 0))

        # Настройки изображения
        image_frame = ttk.Frame(controls_subframe)
        image_frame.pack(side=tk.LEFT, padx=(0, 20))

        self.font_size_label = tk.Label(image_frame,
                                        text=self.texts[self.current_language]["font_size"],
                                        bg=self.colors['bg_dark'],
                                        fg=self.colors['text_light'],
                                        font=('Arial', 10, 'bold'))
        self.font_size_label.pack(anchor=tk.W)

        self.font_size_var = tk.StringVar(value="12")
        self.font_size_combo = ttk.Combobox(image_frame,
                                            textvariable=self.font_size_var,
                                            values=["8", "10", "12", "14", "16", "18", "20"],
                                            width=8,
                                            state="readonly")
        self.font_size_combo.pack(pady=(5, 0))

        # Символы
        chars_frame = ttk.Frame(controls_subframe)
        chars_frame.pack(side=tk.LEFT, padx=(0, 20))

        self.chars_label = tk.Label(chars_frame,
                                    text=self.texts[self.current_language]["chars"],
                                    bg=self.colors['bg_dark'],
                                    fg=self.colors['text_light'],
                                    font=('Arial', 10, 'bold'))
        self.chars_label.pack(anchor=tk.W)

        self.chars_var = tk.StringVar(value="@%#*+=-:. ")
        self.chars_combo = ttk.Combobox(chars_frame,
                                        textvariable=self.chars_var,
                                        values=[
                                            "@%#*+=-:. ",
                                            "@WM#&8%B$*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. ",
                                            " .:-=+*#%@",
                                            "█▓▒░ ",
                                            "01"
                                        ],
                                        width=15,
                                        state="readonly")
        self.chars_combo.pack(pady=(5, 0))

        # Кнопка генерации
        self.generate_btn = self.create_custom_button(controls_subframe,
                                                      self.texts[self.current_language]["generate"],
                                                      self.generate_ascii)
        self.generate_btn.pack(side=tk.RIGHT)

        # Фрейм для настроек разрешения
        resolution_frame = ttk.Frame(main_frame)
        resolution_frame.pack(fill=tk.X, pady=15)

        # Надпись настроек разрешения
        self.resolution_label = tk.Label(resolution_frame,
                                         text=self.texts[self.current_language]["resolution_settings"],
                                         bg=self.colors['bg_dark'],
                                         fg=self.colors['accent'],
                                         font=('Arial', 12, 'bold'))
        self.resolution_label.pack(anchor=tk.W, pady=(0, 10))

        # Суб-фрейм для элементов управления разрешением
        resolution_controls_frame = ttk.Frame(resolution_frame)
        resolution_controls_frame.pack(fill=tk.X)

        # Предустановки разрешения
        preset_frame = ttk.Frame(resolution_controls_frame)
        preset_frame.pack(side=tk.LEFT, padx=(0, 30))

        self.preset_label = tk.Label(preset_frame,
                                     text=self.texts[self.current_language]["resolution_preset"],
                                     bg=self.colors['bg_dark'],
                                     fg=self.colors['text_light'],
                                     font=('Arial', 10, 'bold'))
        self.preset_label.pack(anchor=tk.W)

        self.resolution_preset_var = tk.StringVar(value="HD (1280x720)")
        self.resolution_combo = ttk.Combobox(preset_frame,
                                             textvariable=self.resolution_preset_var,
                                             values=list(self.resolution_presets.keys()) + [
                                                 self.texts[self.current_language]["custom_resolution"]],
                                             width=20,
                                             state="readonly")
        self.resolution_combo.pack(pady=(5, 0))
        self.resolution_combo.bind('<<ComboboxSelected>>', self.on_resolution_preset_change)

        # Масштаб
        scale_frame = ttk.Frame(resolution_controls_frame)
        scale_frame.pack(side=tk.LEFT, padx=(0, 30))

        self.scale_label = tk.Label(scale_frame,
                                    text=self.texts[self.current_language]["scale_factor"],
                                    bg=self.colors['bg_dark'],
                                    fg=self.colors['text_light'],
                                    font=('Arial', 10, 'bold'))
        self.scale_label.pack(anchor=tk.W)

        self.scale_var = tk.StringVar(value="2.0")
        self.scale_scale = tk.Scale(scale_frame,
                                    from_=0.5,
                                    to=5.0,
                                    resolution=0.1,
                                    orient=tk.HORIZONTAL,
                                    variable=self.scale_var,
                                    bg=self.colors['bg_dark'],
                                    fg=self.colors['text_light'],
                                    highlightbackground=self.colors['bg_dark'],
                                    length=150)
        self.scale_scale.pack(pady=(5, 0))

        # Произвольное разрешение
        custom_frame = ttk.Frame(resolution_controls_frame)
        custom_frame.pack(side=tk.LEFT, padx=(0, 20))

        self.custom_label = tk.Label(custom_frame,
                                     text=self.texts[self.current_language]["custom_resolution"],
                                     bg=self.colors['bg_dark'],
                                     fg=self.colors['text_light'],
                                     font=('Arial', 10, 'bold'))
        self.custom_label.pack(anchor=tk.W)

        # Фрейм для полей ввода ширины и высоты
        custom_input_frame = ttk.Frame(custom_frame)
        custom_input_frame.pack(pady=(5, 0))

        # Ширина
        width_custom_frame = ttk.Frame(custom_input_frame)
        width_custom_frame.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(width_custom_frame,
                 text=self.texts[self.current_language]["width_px"],
                 bg=self.colors['bg_dark'],
                 fg=self.colors['text_light'],
                 font=('Arial', 8)).pack()

        self.custom_width_var = tk.StringVar(value="1280")
        self.custom_width_entry = tk.Entry(width_custom_frame,
                                           textvariable=self.custom_width_var,
                                           width=6,
                                           bg='#ffffff',
                                           fg='#000000',
                                           font=('Arial', 8),
                                           justify='center')
        self.custom_width_entry.pack(pady=(2, 0))

        # Высота
        height_custom_frame = ttk.Frame(custom_input_frame)
        height_custom_frame.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(height_custom_frame,
                 text=self.texts[self.current_language]["height_px"],
                 bg=self.colors['bg_dark'],
                 fg=self.colors['text_light'],
                 font=('Arial', 8)).pack()

        self.custom_height_var = tk.StringVar(value="720")
        self.custom_height_entry = tk.Entry(height_custom_frame,
                                            textvariable=self.custom_height_var,
                                            width=6,
                                            bg='#ffffff',
                                            fg='#000000',
                                            font=('Arial', 8),
                                            justify='center')
        self.custom_height_entry.pack(pady=(2, 0))

        # Чекбокс сохранения пропорций
        self.maintain_ratio_var = tk.BooleanVar(value=True)
        self.maintain_ratio_cb = tk.Checkbutton(custom_frame,
                                                text=self.texts[self.current_language]["maintain_ratio"],
                                                variable=self.maintain_ratio_var,
                                                bg=self.colors['bg_dark'],
                                                fg=self.colors['text_light'],
                                                selectcolor=self.colors['bg_medium'],
                                                font=('Arial', 8))
        self.maintain_ratio_cb.pack(pady=(5, 0))

        # Фрейм для предпросмотра
        preview_frame = ttk.Frame(main_frame)
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=15)

        # Левая панель - оригинальное изображение
        left_frame = ttk.Frame(preview_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))

        self.preview_title = tk.Label(left_frame,
                                      text=self.texts[self.current_language]["original"],
                                      bg=self.colors['bg_dark'],
                                      fg=self.colors['accent'],
                                      font=('Arial', 11, 'bold'))
        self.preview_title.pack(anchor=tk.W, pady=(0, 8))

        self.image_canvas = tk.Canvas(left_frame,
                                      bg=self.colors['bg_medium'],
                                      width=450,
                                      height=450,
                                      highlightthickness=2,
                                      highlightbackground=self.colors['accent'])
        self.image_canvas.pack(fill=tk.BOTH, expand=True, pady=5)

        # Правая панель - ASCII арт
        right_frame = ttk.Frame(preview_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(15, 0))

        self.ascii_title = tk.Label(right_frame,
                                    text=self.texts[self.current_language]["ascii_art"],
                                    bg=self.colors['bg_dark'],
                                    fg=self.colors['accent'],
                                    font=('Arial', 11, 'bold'))
        self.ascii_title.pack(anchor=tk.W, pady=(0, 8))

        # Текстовое поле для ASCII арта с прокруткой
        text_frame = tk.Frame(right_frame, bg=self.colors['bg_dark'])
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.ascii_text = scrolledtext.ScrolledText(text_frame,
                                                    bg='#001a00',
                                                    fg=self.colors['accent'],
                                                    font=('Courier New', 4),
                                                    wrap=tk.NONE,
                                                    insertbackground=self.colors['accent'],
                                                    selectbackground=self.colors['accent_hover'],
                                                    borderwidth=2,
                                                    relief='solid',
                                                    cursor='arrow')

        # Добавляем полосы прокрутки
        v_scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.ascii_text.yview)
        h_scrollbar = ttk.Scrollbar(text_frame, orient=tk.HORIZONTAL, command=self.ascii_text.xview)
        self.ascii_text.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.ascii_text.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')

        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)

        # Панель управления
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=20)

        # Кнопки управления с улучшенной видимостью
        self.copy_btn = self.create_custom_button(control_frame,
                                                  self.texts[self.current_language]["copy"],
                                                  self.copy_to_clipboard, width=20)
        self.copy_btn.pack(side=tk.LEFT, padx=(0, 15))

        self.save_txt_btn = self.create_custom_button(control_frame,
                                                      self.texts[self.current_language]["save_txt"],
                                                      self.save_ascii, width=15)
        self.save_txt_btn.pack(side=tk.LEFT, padx=(0, 15))

        self.save_img_btn = self.create_custom_button(control_frame,
                                                      self.texts[self.current_language]["save_img"],
                                                      self.save_as_image, width=18)
        self.save_img_btn.pack(side=tk.LEFT, padx=(0, 15))

        self.preview_img_btn = self.create_custom_button(control_frame,
                                                         self.texts[self.current_language]["preview"],
                                                         self.preview_image_output, width=18)
        self.preview_img_btn.pack(side=tk.LEFT)

        # Статус бар с улучшенной видимостью
        status_frame = tk.Frame(main_frame, bg=self.colors['bg_light'], height=30)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        status_frame.pack_propagate(False)

        self.status_var = tk.StringVar(value=self.texts[self.current_language]["status_ready"])
        self.status_bar = tk.Label(status_frame,
                                   textvariable=self.status_var,
                                   bg=self.colors['bg_light'],
                                   fg=self.colors['text'],
                                   font=('Arial', 10, 'bold'),
                                   pady=8)
        self.status_bar.pack(fill=tk.X)

    def on_resolution_preset_change(self, event):
        """Обработка изменения предустановки разрешения"""
        preset = self.resolution_preset_var.get()
        if preset == self.texts[self.current_language]["custom_resolution"]:
            # Активируем поля для произвольного разрешения
            self.custom_width_entry.config(state='normal')
            self.custom_height_entry.config(state='normal')
        else:
            # Деактивируем поля и устанавливаем значения из пресета
            self.custom_width_entry.config(state='disabled')
            self.custom_height_entry.config(state='disabled')
            if preset in self.resolution_presets:
                width, height = self.resolution_presets[preset]
                self.custom_width_var.set(str(width))
                self.custom_height_var.set(str(height))

    def get_output_resolution(self):
        """Получение разрешения для сохранения изображения"""
        preset = self.resolution_preset_var.get()

        if preset == self.texts[self.current_language]["custom_resolution"]:
            # Произвольное разрешение
            try:
                width = int(self.custom_width_var.get())
                height = int(self.custom_height_var.get())
                if width > 0 and height > 0:
                    return (width, height)
                else:
                    raise ValueError("Resolution must be positive")
            except ValueError:
                messagebox.showerror(
                    "Ошибка" if self.current_language == "ru" else "Error",
                    "Некорректное разрешение!" if self.current_language == "ru" else "Invalid resolution!"
                )
                return None
        else:
            # Предустановленное разрешение с учетом масштаба
            if preset in self.resolution_presets:
                base_width, base_height = self.resolution_presets[preset]
                scale_factor = float(self.scale_var.get())
                width = int(base_width * scale_factor)
                height = int(base_height * scale_factor)
                return (width, height)

        return (1280, 720)  # Fallback

    def toggle_language(self):
        """Переключение языка интерфейса"""
        self.current_language = "en" if self.current_language == "ru" else "ru"
        self.update_interface_text()

    def update_interface_text(self):
        """Обновление всех текстов интерфейса"""
        texts = self.texts[self.current_language]

        # Обновление заголовка окна
        self.root.title("ASCII Art Generator" if self.current_language == "en" else "Генератор ASCII Арта")

        # Обновление всех элементов интерфейса
        self.title_label.config(text=texts["title"])
        self.language_btn.config(text=texts["language"])
        self.coffee_btn.config(text=texts["coffee"])
        self.upload_btn.config(text=texts["load_image"])
        self.file_label.config(text=texts["no_file"] if not self.image_path else os.path.basename(self.image_path))
        self.settings_label.config(text=texts["settings"])
        self.width_label.config(text=texts["width"])
        self.contrast_label.config(text=texts["contrast"])
        self.sharpness_label.config(text=texts["sharpness"])
        self.font_size_label.config(text=texts["font_size"])
        self.chars_label.config(text=texts["chars"])
        self.generate_btn.config(text=texts["generate"])
        self.preview_title.config(text=texts["original"])
        self.ascii_title.config(text=texts["ascii_art"])
        self.copy_btn.config(text=texts["copy"])
        self.save_txt_btn.config(text=texts["save_txt"])
        self.save_img_btn.config(text=texts["save_img"])
        self.preview_img_btn.config(text=texts["preview"])

        # Обновление настроек разрешения
        self.resolution_label.config(text=texts["resolution_settings"])
        self.preset_label.config(text=texts["resolution_preset"])
        self.scale_label.config(text=texts["scale_factor"])
        self.custom_label.config(text=texts["custom_resolution"])
        self.maintain_ratio_cb.config(text=texts["maintain_ratio"])

        # Обновление комбобокса разрешения
        current_preset = self.resolution_preset_var.get()
        presets = list(self.resolution_presets.keys()) + [texts["custom_resolution"]]
        self.resolution_combo.config(values=presets)

        # Если текущий пресет был "custom", обновляем его текст
        if current_preset == self.texts["en" if self.current_language == "ru" else "ru"]["custom_resolution"]:
            self.resolution_preset_var.set(texts["custom_resolution"])

        # Обновление статуса
        current_status = self.status_var.get()
        if "Готов" in current_status or "Ready" in current_status:
            self.status_var.set(texts["status_ready"])
        elif "Загружено" in current_status or "Loaded" in current_status:
            filename = os.path.basename(self.image_path) if self.image_path else ""
            self.status_var.set(texts["status_loaded"].format(filename))
        elif "успешно" in current_status or "successfully" in current_status:
            self.status_var.set(texts["status_success"])

    def generate_qr_code(self, url, size=200):
        """Генерация QR-кода для ссылки"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)

        qr_image = qr.make_image(fill_color="#4CAF50", back_color="#0a2f0a")
        qr_image = qr_image.resize((size, size), Image.Resampling.LANCZOS)

        return ImageTk.PhotoImage(qr_image)

    def show_coffee_dialog(self):
        """Показ диалога поддержки"""
        texts = self.texts[self.current_language]

        coffee_window = tk.Toplevel(self.root)
        coffee_window.title(texts["coffee_title"])
        coffee_window.geometry("600x500")
        coffee_window.configure(bg='#0a2f0a')
        coffee_window.resizable(False, False)

        # Центрирование окна
        coffee_window.transient(self.root)
        coffee_window.grab_set()

        # Содержимое окна
        content_frame = tk.Frame(coffee_window, bg='#0a2f0a', padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Иконка кофе
        coffee_emoji = tk.Label(content_frame, text="☕", font=('Arial', 48),
                                bg='#0a2f0a', fg='#FF6B35')
        coffee_emoji.pack(pady=(10, 10))

        # Сообщение
        message_label = tk.Label(content_frame, text=texts["coffee_message"],
                                 bg='#0a2f0a', fg='#e0f0e0', font=('Arial', 11),
                                 wraplength=400, justify=tk.CENTER)
        message_label.pack(pady=(0, 20))

        # Фрейм для QR-кода и ссылки
        link_frame = tk.Frame(content_frame, bg='#0a2f0a')
        link_frame.pack(pady=10)

        # Генерация QR-кода
        qr_photo = self.generate_qr_code(self.support_url, 150)
        qr_label = tk.Label(link_frame, image=qr_photo, bg='#0a2f0a')
        qr_label.image = qr_photo  # Сохраняем ссылку
        qr_label.pack(side=tk.LEFT, padx=(0, 20))

        # Правая часть с ссылкой
        right_frame = tk.Frame(link_frame, bg='#0a2f0a')
        right_frame.pack(side=tk.LEFT)

        # Текст под QR-кодом
        qr_text = tk.Label(right_frame, text=texts["qr_message"],
                           bg='#0a2f0a', fg='#a0c0a0', font=('Arial', 10))
        qr_text.pack(pady=(0, 10))

        # Ссылка
        link_label = tk.Label(right_frame, text=self.support_url,
                              bg='#0a2f0a', fg='#4CAF50', font=('Arial', 10, 'bold'),
                              cursor='hand2')
        link_label.pack(pady=5)
        link_label.bind('<Button-1>', lambda e: self.open_support_link())

        # Подсказка для ссылки
        link_hint = tk.Label(right_frame,
                             text="(Нажмите чтобы открыть)" if self.current_language == "ru" else "(Click to open)",
                             bg='#0a2f0a', fg='#a0c0a0', font=('Arial', 8))
        link_hint.pack()

        # Кнопки
        buttons_frame = tk.Frame(content_frame, bg='#0a2f0a')
        buttons_frame.pack(pady=20)

        # Кнопка поддержки (открывает ссылку)
        support_btn = self.create_custom_button(buttons_frame, texts["coffee_button"],
                                                self.open_support_link, width=22, coffee=True)
        support_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Кнопка копирования ссылки
        copy_link_btn = self.create_custom_button(buttons_frame, "📋 " + (
            "Копировать ссылку" if self.current_language == "ru" else "Copy Link"),
                                                  self.copy_support_link, width=18)
        copy_link_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Кнопка закрытия
        close_btn = self.create_custom_button(buttons_frame,
                                              "✖️ " + ("Закрыть" if self.current_language == "ru" else "Close"),
                                              coffee_window.destroy, width=15)
        close_btn.pack(side=tk.LEFT)

    def open_support_link(self):
        """Открытие ссылки для поддержки"""
        webbrowser.open(self.support_url)

    def copy_support_link(self):
        """Копирование ссылки поддержки в буфер обмена"""
        self.root.clipboard_clear()
        self.root.clipboard_append(self.support_url)
        messagebox.showinfo(
            "Успех" if self.current_language == "ru" else "Success",
            "Ссылка скопирована в буфер обмена!" if self.current_language == "ru" else "Link copied to clipboard!"
        )

    def load_image(self):
        """Загрузка изображения"""
        file_path = filedialog.askopenfilename(
            title="Выберите аватарку" if self.current_language == "ru" else "Select avatar",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff")]
        )

        if file_path:
            self.image_path = file_path
            filename = os.path.basename(file_path)
            self.file_label.config(text=filename)
            self.show_preview_image()
            self.status_var.set(self.texts[self.current_language]["status_loaded"].format(filename))

    def show_preview_image(self):
        """Показ превью изображения"""
        if not self.image_path:
            return

        try:
            image = Image.open(self.image_path)
            # Масштабируем для превью
            image.thumbnail((450, 450))
            self.preview_image = ImageTk.PhotoImage(image)

            self.image_canvas.delete("all")
            canvas_width = self.image_canvas.winfo_width()
            canvas_height = self.image_canvas.winfo_height()

            if canvas_width > 1 and canvas_height > 1:
                x = canvas_width // 2
                y = canvas_height // 2
            else:
                x, y = 225, 225

            self.image_canvas.create_image(x, y, image=self.preview_image, anchor=tk.CENTER)

        except Exception as e:
            messagebox.showerror("Ошибка" if self.current_language == "ru" else "Error",
                                 f"Не удалось загрузить изображение: {e}" if self.current_language == "ru" else f"Failed to load image: {e}")

    def generate_ascii(self):
        """Генерация ASCII арта"""
        if not self.image_path:
            messagebox.showwarning(
                "Предупреждение" if self.current_language == "ru" else "Warning",
                "Сначала загрузите изображение!" if self.current_language == "ru" else "Please load an image first!"
            )
            return

        try:
            width = int(self.width_var.get())
            ascii_chars = self.chars_var.get()
            contrast = float(self.contrast_var.get())
            sharpness = float(self.sharpness_var.get())
            font_size = int(self.font_size_var.get())

            if width <= 0 or width > 300:
                messagebox.showwarning(
                    "Предупреждение" if self.current_language == "ru" else "Warning",
                    "Ширина должна быть от 1 до 300" if self.current_language == "ru" else "Width must be between 1 and 300"
                )
                return

            if not ascii_chars:
                messagebox.showwarning(
                    "Предупреждение" if self.current_language == "ru" else "Warning",
                    "Введите символы для ASCII!" if self.current_language == "ru" else "Please enter ASCII characters!"
                )
                return

            self.status_var.set(self.texts[self.current_language]["status_generating"])
            self.generate_btn.config(state='disabled')
            self.root.update()

            # Генерация ASCII
            self.ascii_art, self.ascii_image = self.image_to_ascii(
                self.image_path, width, ascii_chars, contrast, sharpness, font_size
            )

            # Показ результата
            self.ascii_text.delete(1.0, tk.END)
            self.ascii_text.insert(1.0, self.ascii_art)

            self.status_var.set(self.texts[self.current_language]["status_success"])

        except ValueError as e:
            messagebox.showerror(
                "Ошибка" if self.current_language == "ru" else "Error",
                f"Проверьте правильность введенных значений: {e}" if self.current_language == "ru" else f"Check the entered values: {e}"
            )
        except Exception as e:
            messagebox.showerror(
                "Ошибка" if self.current_language == "ru" else "Error",
                f"Ошибка генерации: {e}" if self.current_language == "ru" else f"Generation error: {e}"
            )
            self.status_var.set(self.texts[self.current_language]["status_error"])
        finally:
            self.generate_btn.config(state='normal')

    def image_to_ascii(self, image_path, output_width=120, ascii_chars=None, contrast=2.0, sharpness=2.0, font_size=12):
        """Преобразование изображения в ASCII арт с максимальным качеством"""
        if ascii_chars is None:
            ascii_chars = "@%#*+=-:. "

        try:
            # Загружаем изображение
            img = Image.open(image_path)
            img = img.convert("L")  # В grayscale

            # Увеличиваем контрастность
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(contrast)

            # Увеличиваем резкость
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(sharpness)

            # Яркость и детализация
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.1)

            # Вычисляем высоту с оптимальным соотношением
            width, height = img.size
            aspect_ratio = height / width
            output_height = int(output_width * aspect_ratio * 0.55)

            # Увеличиваем разрешение для большей детализации
            if output_width < 100:
                resize_width = output_width * 2
                resize_height = int(resize_width * aspect_ratio * 0.55)
                img_large = img.resize((resize_width, resize_height), Image.LANCZOS)
            else:
                img_large = img.resize((output_width, output_height), Image.LANCZOS)

            # Преобразуем в numpy array
            img_array = np.array(img_large, dtype=np.float32)

            # Агрессивная нормализация для улучшения контраста
            img_min = img_array.min()
            img_max = img_array.max()
            if img_max > img_min:
                img_normalized = (img_array - img_min) / (img_max - img_min)
            else:
                img_normalized = img_array / 255.0

            # Нелинейное преобразование для улучшения деталей
            img_normalized = np.power(img_normalized, 0.7)

            # Адаптивное квантование
            quantized = (img_normalized * (len(ascii_chars) - 1)).astype(int)

            # Создаем ASCII арт
            ascii_art = []
            for i in range(0, quantized.shape[0], 2 if output_width < 100 else 1):
                row = quantized[i]
                line = "".join(ascii_chars[min(pixel, len(ascii_chars) - 1)] for pixel in row)
                ascii_art.append(line)

            # Создаем изображение ASCII арта с улучшенным качеством
            ascii_image = self.create_high_quality_ascii_image(ascii_art, ascii_chars, font_size)

            return "\n".join(ascii_art), ascii_image

        except Exception as e:
            raise Exception(f"Ошибка обработки изображения: {e}")

    def create_high_quality_ascii_image(self, ascii_art, ascii_chars, font_size=12):
        """Создает высококачественное изображение из ASCII арта"""
        if not ascii_art:
            return None

        # Пробуем разные моноширинные шрифты
        font_paths = [
            "cour.ttf", "courbd.ttf", "courbi.ttf", "couri.ttf",  # Courier
            "consola.ttf", "consolab.ttf", "consolai.ttf", "consolaz.ttf",  # Consolas
            "lucon.ttf",  # Lucida Console
            "DejaVuSansMono.ttf"  # DejaVu Sans Mono
        ]

        font = None
        for font_path in font_paths:
            try:
                font = ImageFont.truetype(font_path, font_size)
                break
            except:
                continue

        # Если не нашли шрифт, используем стандартный
        if font is None:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()

        # Получаем размеры символов
        try:
            # Пробуем получить точные размеры символа
            bbox = font.getbbox("A")
            char_width = bbox[2] - bbox[0]
            char_height = bbox[3] - bbox[1]
        except:
            # Fallback размеры
            char_width = font_size // 2 + 2
            char_height = font_size + 4

        # Добавляем отступы для лучшей читаемости
        char_width = max(char_width, 6)
        char_height = max(char_height, 10)

        # Размеры изображения с отступами
        img_width = len(ascii_art[0]) * char_width + 20
        img_height = len(ascii_art) * char_height + 20

        # Создаем изображение с антиалиасингом
        image = Image.new('RGB', (img_width, img_height), color='#001a00')  # Темно-зеленый фон
        draw = ImageDraw.Draw(image)

        # Рисуем ASCII арт с улучшенным рендерингом
        y = 10
        for line in ascii_art:
            x = 10
            for char in line:
                if char in ascii_chars:
                    brightness = ascii_chars.index(char) / len(ascii_chars)
                else:
                    brightness = 0.5

                # Улучшенная цветовая схема - от темно-зеленого к ярко-зеленому
                if brightness < 0.3:
                    color = (0, 80, 0)  # Очень темный зеленый
                elif brightness < 0.6:
                    color = (0, 160, 0)  # Средний зеленый
                else:
                    color = (50, 255, 50)  # Яркий зеленый

                # Добавляем небольшую тень для лучшей читаемости
                draw.text((x + 1, y + 1), char, fill=(0, 20, 0), font=font)
                draw.text((x, y), char, fill=color, font=font)

                x += char_width
            y += char_height

        # Применяем легкое увеличение резкости к итоговому изображению
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.2)

        return image

    def save_ascii(self):
        """Сохранение ASCII арта в текстовый файл"""
        if not self.ascii_art:
            messagebox.showwarning(
                "Предупреждение" if self.current_language == "ru" else "Warning",
                "Сначала сгенерируйте ASCII арт!" if self.current_language == "ru" else "Please generate ASCII art first!"
            )
            return

        file_path = filedialog.asksaveasfilename(
            title="Сохранить ASCII арт как текст" if self.current_language == "ru" else "Save ASCII art as text",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(self.ascii_art)
                messagebox.showinfo(
                    "Успех" if self.current_language == "ru" else "Success",
                    f"ASCII арт сохранен в:\n{file_path}" if self.current_language == "ru" else f"ASCII art saved to:\n{file_path}"
                )
                self.status_var.set(
                    self.texts[self.current_language]["status_saved_txt"].format(os.path.basename(file_path)))
            except Exception as e:
                messagebox.showerror(
                    "Ошибка" if self.current_language == "ru" else "Error",
                    f"Не удалось сохранить файл: {e}" if self.current_language == "ru" else f"Failed to save file: {e}"
                )

    def save_as_image(self):
        """Сохранение ASCII арта как изображение с настраиваемым разрешением"""
        if not self.ascii_image:
            messagebox.showwarning(
                "Предупреждение" if self.current_language == "ru" else "Warning",
                "Сначала сгенерируйте ASCII арт!" if self.current_language == "ru" else "Please generate ASCII art first!"
            )
            return

        # Получаем выбранное разрешение
        resolution = self.get_output_resolution()
        if not resolution:
            return

        output_width, output_height = resolution

        file_path = filedialog.asksaveasfilename(
            title="Сохранить ASCII арт как изображение" if self.current_language == "ru" else "Save ASCII art as image",
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("All files", "*.*")
            ]
        )

        if file_path:
            try:
                # Масштабируем изображение до нужного разрешения
                scaled_image = self.ascii_image.resize((output_width, output_height), Image.LANCZOS)

                # Для JPEG устанавливаем высокое качество
                if file_path.lower().endswith(('.jpg', '.jpeg')):
                    scaled_image.save(file_path, 'JPEG', quality=95, optimize=True)
                else:
                    scaled_image.save(file_path, 'PNG', optimize=True)

                messagebox.showinfo(
                    "Успех" if self.current_language == "ru" else "Success",
                    f"ASCII арт сохранен как изображение {output_width}x{output_height}:\n{file_path}"
                    if self.current_language == "ru" else
                    f"ASCII art saved as image {output_width}x{output_height}:\n{file_path}"
                )
                self.status_var.set(
                    self.texts[self.current_language]["status_saved_img"].format(
                        f"{os.path.basename(file_path)} ({output_width}x{output_height})"
                    )
                )
            except Exception as e:
                messagebox.showerror(
                    "Ошибка" if self.current_language == "ru" else "Error",
                    f"Не удалось сохранить изображение: {e}" if self.current_language == "ru" else f"Failed to save image: {e}"
                )

    def preview_image_output(self):
        """Предпросмотр итогового изображения"""
        if not self.ascii_image:
            messagebox.showwarning(
                "Предупреждение" if self.current_language == "ru" else "Warning",
                "Сначала сгенерируйте ASCII арт!" if self.current_language == "ru" else "Please generate ASCII art first!"
            )
            return

        # Получаем выбранное разрешение для предпросмотра
        resolution = self.get_output_resolution()
        if not resolution:
            return

        output_width, output_height = resolution

        # Создаем окно предпросмотра
        preview_window = tk.Toplevel(self.root)
        preview_window.title(
            f"Предпросмотр ASCII ({output_width}x{output_height})"
            if self.current_language == "ru" else
            f"ASCII Preview ({output_width}x{output_height})"
        )
        preview_window.geometry("800x600")
        preview_window.configure(bg='#0a2f0a')

        # Конвертируем PIL Image в PhotoImage для Tkinter
        try:
            # Масштабируем для предпросмотра
            preview_img = self.ascii_image.resize((output_width, output_height), Image.LANCZOS)
            preview_img.thumbnail((750, 550))  # Ограничиваем размер для окна
            photo = ImageTk.PhotoImage(preview_img)

            # Создаем canvas для отображения
            canvas = tk.Canvas(preview_window, bg='#0a2f0a', width=750, height=550)
            canvas.pack(pady=20)
            canvas.create_image(375, 275, image=photo, anchor=tk.CENTER)

            # Информация о разрешении
            info_label = tk.Label(preview_window,
                                  text=f"Разрешение: {output_width} x {output_height}" if self.current_language == "ru" else f"Resolution: {output_width} x {output_height}",
                                  bg='#0a2f0a', fg='#a0c0a0', font=('Arial', 10))
            info_label.pack(pady=(0, 10))

            # Сохраняем ссылку на изображение
            canvas.image = photo

        except Exception as e:
            messagebox.showerror(
                "Ошибка" if self.current_language == "ru" else "Error",
                f"Не удалось создать предпросмотр: {e}" if self.current_language == "ru" else f"Failed to create preview: {e}"
            )

    def copy_to_clipboard(self):
        """Копирование ASCII арта в буфер обмена"""
        if not self.ascii_art:
            messagebox.showwarning(
                "Предупреждение" if self.current_language == "ru" else "Warning",
                "Сначала сгенерируйте ASCII арт!" if self.current_language == "ru" else "Please generate ASCII art first!"
            )
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(self.ascii_art)
        self.status_var.set(self.texts[self.current_language]["status_copied"])
        messagebox.showinfo(
            "Успех" if self.current_language == "ru" else "Success",
            "ASCII арт скопирован в буфер обмена!" if self.current_language == "ru" else "ASCII art copied to clipboard!"
        )


def main():
    root = tk.Tk()
    app = ASCIIArtGenerator(root)
    root.mainloop()


if __name__ == "__main__":
    main()