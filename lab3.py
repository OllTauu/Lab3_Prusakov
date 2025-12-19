import tkinter as tk
from tkinter import ttk
import time
import threading

class TimerStopwatchApp:
    def __init__(self, root):
        # Сохраняем ссылку на главное окно в переменную экземпляра класса
        self.root = root
        self.root.title("Таймер-секундомер")
        self.root.minsize(400, 300)
        # Инициализируем переменные для хранения состояния программы
        self._init_variables()
        self._create_widgets()
        self._create_menu()
        self._setup_window_closing()
        # НАСТРОЙКА РАСТЯЖЕНИЯ ОКОНА
        self._setup_responsive_layout()

    def _setup_responsive_layout(self): # НАСТРОЙКА РАСТЯЖЕНИЯ ОКОНА
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        main_frame = self.root.winfo_children()[0]
        main_frame.columnconfigure(0, weight=1)

        main_frame.rowconfigure(0, weight=1)  # Время - растягивается
        main_frame.rowconfigure(1, weight=0)  # Кнопки - не растягиваются
        main_frame.rowconfigure(2, weight=0)  # Настройки таймера - не растягивается
        main_frame.rowconfigure(3, weight=0)  # Информация - не растягивается

    def _init_variables(self):
        # Флаг, указывающий, запущен ли таймер/секундомер
        self.running = False
        self.start_time = 0
        # Время на момент паузы (для секундомера)
        self.pause_time = 0
        # Объект потока выполнения, чтобы таймер обновлялся независимо от основного потока
        self.thread = None
        # Режим работы: 'stopwatch' (секундомер) или 'timer' (таймер)
        self.mode = 'stopwatch'
        # Время для таймера (в секундах)
        self.timer_duration = 60

    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Фрейм для отображения времени (самый большой элемент)
        time_frame = ttk.LabelFrame(main_frame, text="Время", padding="20")
        time_frame.grid(row=0, column=0, columnspan=3, pady=(0, 10), sticky=(tk.W, tk.E, tk.N, tk.S))
        time_frame.columnconfigure(0, weight=1)  # Единственная колонка растягивается
        time_frame.rowconfigure(0, weight=1)  # Единственная строка растягивается

        # Фрейм для кнопок управления
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=1, column=0, columnspan=3, pady=(0, 10))

        # Фрейм для настроек таймера (виден только в режиме таймера)
        self.timer_settings_frame = ttk.LabelFrame(main_frame, text="Настройки таймера", padding="10")
        self.timer_settings_frame.grid(row=2, column=0, columnspan=3, pady=(0, 10), sticky=(tk.W, tk.E))

        # Фрейм для информации о программе
        info_frame = ttk.Frame(main_frame)
        info_frame.grid(row=3, column=0, columnspan=3, pady=(10, 0), sticky=(tk.W, tk.E, tk.S))

        # ВИДЖЕТ ДЛЯ ОТОБРАЖЕНИЯ ВРЕМЕНИ
        self.time_label = tk.Label(
            time_frame,
            text="00:00:00.00",
            font=("Arial", 48, "bold"),
            fg="blue"
        )
        self.time_label.pack(fill=tk.BOTH, expand=True)

        # СОЗДАНИЕ КНОПОК УПРАВЛЕНИЯ
        self.start_button = ttk.Button(
            control_frame,
            text="Старт",
            command=self.start,
            width=10
        )
        self.start_button.grid(row=0, column=0, padx=5)

        self.pause_button = ttk.Button(
            control_frame,
            text="Пауза",
            command=self.pause,
            width=10,
            state=tk.DISABLED  # Изначально кнопка неактивна
        )
        self.pause_button.grid(row=0, column=1, padx=5)

        self.reset_button = ttk.Button(
            control_frame,
            text="Сброс",
            command=self.reset,
            width=10
        )
        self.reset_button.grid(row=0, column=2, padx=5)

        # СОЗДАНИЕ ПЕРЕКЛЮЧАТЕЛЯ РЕЖИМОВ
        mode_frame = ttk.Frame(control_frame)
        mode_frame.grid(row=1, column=0, columnspan=3, pady=(10, 0))
        ttk.Label(mode_frame, text="Режим:").pack(side=tk.LEFT, padx=(0, 10))

        # Combobox - выпадающий список, позволяет выбрать один вариант из нескольких
        self.mode_combo = ttk.Combobox(
            mode_frame,
            values=["Секундомер", "Таймер"],
            state="readonly",  # Только выбор из списка, нельзя вводить свой текст
            width=15
        )
        self.mode_combo.pack(side=tk.LEFT)
        self.mode_combo.current(0)
        self.mode_combo.bind("<<ComboboxSelected>>", self.on_mode_changed)
        # bind связывает событие (выбор в комбобоксе) с функцией-обработчиком

        # СОЗДАНИЕ НАСТРОЕК ТАЙМЕРА
        # Поля ввода для установки времени таймера
        timer_input_frame = ttk.Frame(self.timer_settings_frame)
        timer_input_frame.pack()

        # Часы
        ttk.Label(timer_input_frame, text="Часы:").grid(row=0, column=0, padx=(0, 5))
        self.hours_spinbox = ttk.Spinbox(
            timer_input_frame,
            from_=0,
            to=23,
            width=5,
            validate='key'
        )
        self.hours_spinbox.grid(row=0, column=1, padx=(0, 10))
        self.hours_spinbox.insert(0, "0")  # Устанавливаем начальное значение

        # Минуты
        ttk.Label(timer_input_frame, text="Минуты:").grid(row=0, column=2, padx=(0, 5))
        self.minutes_spinbox = ttk.Spinbox(
            timer_input_frame,
            from_=0,
            to=59,
            width=5,
            validate='key'
        )
        self.minutes_spinbox.grid(row=0, column=3, padx=(0, 10))
        self.minutes_spinbox.insert(0, "1")  # 1 минута по умолчанию

        # Секунды
        ttk.Label(timer_input_frame, text="Секунды:").grid(row=0, column=4, padx=(0, 5))
        self.seconds_spinbox = ttk.Spinbox(
            timer_input_frame,
            from_=0,
            to=59,
            width=5,
            validate='key'
        )
        self.seconds_spinbox.grid(row=0, column=5)
        self.seconds_spinbox.insert(0, "0")

        # Скрываем настройки таймера изначально (пока выбран секундомер)
        self.timer_settings_frame.grid_remove()

        # СОЗДАНИЕ ИНФОРМАЦИОННОГО ФРЕЙМА
        self.status_label = ttk.Label(
            info_frame,
            text="Выберите режим и нажмите \"Старт\"",
            font=("Arial", 10)
        )
        self.status_label.pack()

        ttk.Label(
            info_frame,
            text="Таймер-секундомер",
            font=("Arial", 8),
            foreground="gray"
        ).pack(pady=(5, 0))

    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        # Создаем пункт меню "Файл"
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)  # Добавляем в главное меню
        # Добавляем подпункты в меню "Файл"
        file_menu.add_command(label="О программе", command=self.show_about)
        file_menu.add_separator()  # Разделительная линия
        file_menu.add_command(label="Выход", command=self.root.quit)
        # Создаем пункт меню "Настройки"
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Настройки", menu=settings_menu)
        # Подпункты для настройки размеров окна
        settings_menu.add_command(label="Маленькое окно (400x300)",
                                  command=lambda: self.resize_window(400, 300))
        settings_menu.add_command(label="Среднее окно (500x400)",
                                  command=lambda: self.resize_window(500, 400))
        settings_menu.add_command(label="Большое окно (600x500)",
                                  command=lambda: self.resize_window(600, 500))
        settings_menu.add_separator()
        settings_menu.add_command(label="Развернуть на весь экран",
                                  command=self.toggle_fullscreen)
        # Создаем пункт меню "Помощь"
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="Инструкция", command=self.show_help)

    def _setup_window_closing(self):
        # Протокол WM_DELETE_WINDOW вызывается при попытке закрыть окно
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # ОСНОВНЫЕ МЕТОДЫ УПРАВЛЕНИЯ
    def start(self):
        try:
            if self.running:
                return
            self.running = True
            self.status_label.config(text="Отсчет запущен...")
            if self.mode == 'stopwatch':
                self._start_stopwatch()
            else:
                self._start_timer()
            # Меняем состояние кнопок
            self.start_button.config(state=tk.DISABLED)
            self.pause_button.config(state=tk.NORMAL)

        except Exception as e:
            self._handle_error(f"Ошибка при запуске: {e}")

    def _start_stopwatch(self):
        if self.pause_time > 0:
            # Корректируем время начала с учетом паузы
            self.start_time = time.time() - self.pause_time
            self.pause_time = 0
        else:
            self.start_time = time.time()
        self._start_update_thread()

    def _start_timer(self):
        try:
            hours = int(self.hours_spinbox.get())
            minutes = int(self.minutes_spinbox.get())
            seconds = int(self.seconds_spinbox.get())
            if hours < 0 or minutes < 0 or seconds < 0:
                raise ValueError("Время не может быть отрицательным")
            if hours >= 24:
                raise ValueError("Часы должны быть меньше 24")
            if minutes >= 60:
                raise ValueError("Минуты должны быть меньше 60")
            if seconds >= 60:
                raise ValueError("Секунды должны быть меньше 60")
            # Вычисляем общее время в секундах
            self.timer_duration = hours * 3600 + minutes * 60 + seconds
            if self.timer_duration <= 0:
                raise ValueError("Установите время больше 0")
            self.start_time = time.time()
            self._start_update_thread()

        except ValueError as e:
            self._handle_error(f"Некорректные данные: {e}")
            self.running = False
        except Exception as e:
            self._handle_error(f"Ошибка запуска таймера: {e}")
            self.running = False

    def _start_update_thread(self):
        # target - функция, которая будет выполняться в потоке
        self.thread = threading.Thread(target=self._update_time, daemon=True)
        self.thread.start()  # Запускаем поток

    def pause(self):
        try:
            if not self.running:
                return
            self.running = False

            if self.mode == 'stopwatch':
                self.pause_time = time.time() - self.start_time
            self.status_label.config(text="Пауза. Нажмите 'Старт' для продолжения.")
            self.start_button.config(state=tk.NORMAL)
            self.pause_button.config(state=tk.DISABLED)
        except Exception as e:
            self._handle_error(f"Ошибка при паузе: {e}")

    def reset(self):
        try:
            self.running = False
            self.start_time = 0
            self.pause_time = 0
            if self.mode == 'stopwatch':
                self.time_label.config(text="00:00:00.00")
            else:
                self._update_timer_display(self.timer_duration)
            self.status_label.config(text="Готов к новому запуску.")
            self.start_button.config(state=tk.NORMAL)
            self.pause_button.config(state=tk.DISABLED)
        except Exception as e:
            self._handle_error(f"Ошибка при сбросе: {e}")

    def _update_time(self):
        """
        Основной метод обновления времени.
        Выполняется в отдельном потоке.
        Бесконечный цикл, который обновляет отображение времени
        пока self.running == True.
        """
        while self.running:
            try:
                # Вычисляем прошедшее время
                elapsed = time.time() - self.start_time

                # В зависимости от режима
                if self.mode == 'stopwatch':
                    self._update_stopwatch_display(elapsed)
                else:
                    remaining = self.timer_duration - elapsed
                    if remaining <= 0:
                        self._timer_finished()
                        break
                    self._update_timer_display(remaining)
                # Ждем 10 миллисекунд перед следующим обновлением, это уменьшает нагрузку на процессор
                time.sleep(0.01)

            except Exception as e:
                self.root.after(0, lambda: self._handle_error(f"Ошибка в потоке: {e}"))
                break

    def _update_stopwatch_display(self, seconds):
        # Обновляет отображение секундомера
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        hundredths = int((seconds - int(seconds)) * 100)
        time_str = f"{hours:02d}:{minutes:02d}:{secs:02d}.{hundredths:02d}"
        # Обновляем метку (должно выполняться в основном потоке)
        self.root.after(0, lambda: self.time_label.config(text=time_str))

    def _update_timer_display(self, seconds):
        # Обновляет отображение таймера.
        if seconds < 0:
            seconds = 0
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        time_str = f"{hours:02d}:{minutes:02d}:{secs:02d}"
        # Меняем цвет в зависимости от оставшегося времени
        self.root.after(0, lambda: self._update_timer_color(seconds, time_str))

    def _update_timer_color(self, seconds, time_str):
        if seconds > 60:
            color = "green"
        elif seconds > 10:
            color = "orange"
        else:
            color = "red"
        self.time_label.config(text=time_str, fg=color)

    def _timer_finished(self):
        self.running = False
        self.root.after(0, lambda: self.time_label.config(text="00:00:00", fg="white"))
        self.root.after(0, lambda: self.status_label.config(text="Таймер завершен!"))
        self.root.after(0, lambda: self.start_button.config(state=tk.NORMAL))
        self.root.after(0, lambda: self.pause_button.config(state=tk.DISABLED))

    def on_mode_changed(self, event=None):
        try:
            selected = self.mode_combo.get()
            if self.running:
                self.reset()
            if selected == "Секундомер":
                self.mode = 'stopwatch'
                # Скрываем настройки таймера
                self.timer_settings_frame.grid_remove()
                # Сбрасываем отображение
                self.time_label.config(text="00:00:00.00", fg="blue")
                self.status_label.config(text="Секундомер. Нажмите 'Старт'.")
            else:
                self.mode = 'timer'
                # Показываем настройки таймера
                self.timer_settings_frame.grid()
                # Сбрасываем отображение
                self._update_timer_display(self.timer_duration)
                self.status_label.config(text="Таймер. Установите время и нажмите 'Старт'.")
        except Exception as e:
            self._handle_error(f"Ошибка при смене режима: {e}")

    # МЕТОДЫ МЕНЮ И НАСТРОЕК
    def resize_window(self, width, height):
        try: # geometry("ШИРИНАxВЫСОТА") устанавливает размер окна
            self.root.geometry(f"{width}x{height}")
            self.status_label.config(text=f"Размер окна изменен на {width}x{height}")
        except Exception as e:
            self._handle_error(f"Ошибка изменения размера: {e}")

    def toggle_fullscreen(self):
        # Переключает полноэкранный режим.

        try:
            # attributes("-fullscreen", True/False) управляет полноэкранным режимом
            current_state = self.root.attributes("-fullscreen")
            new_state = not current_state
            self.root.attributes("-fullscreen", new_state)

            if new_state:
                self.status_label.config(text="Полноэкранный режим. Esc для выхода.")
            else:
                self.status_label.config(text="Оконный режим.")

        except Exception as e:
            self._handle_error(f"Ошибка переключения режима: {e}")

    def show_about(self):
        try:
            # Toplevel - новое окно поверх главного
            about_window = tk.Toplevel(self.root)
            about_window.title("О программе")
            about_window.geometry("300x200")
            about_window.resizable(False, False)  # Запрещаем изменение размеров
            about_window.grab_set() # Делаем окно модальным (блокирует главное окно)
            about_window.transient(self.root) # Привязываем к главному окну
            ttk.Label(about_window, text="Таймер-секундомер",
                      font=("Arial", 14, "bold")).pack(pady=(20, 10))
            ttk.Label(about_window, text="Версия 1.0").pack()
            ttk.Label(about_window, text="Лабораторная работа").pack(pady=(10, 0))
            ttk.Label(about_window, text="по прикладному программированию").pack()
            ttk.Label(about_window, text="Автор: Прусаков И.Д.").pack(pady=(20, 0))
            ttk.Button(about_window, text="Закрыть",
                       command=about_window.destroy).pack(pady=20)
        except Exception as e:
            self._handle_error(f"Ошибка открытия окна: {e}")

    def show_help(self): # Показывает окно с инструкцией.
        try:
            help_window = tk.Toplevel(self.root)
            help_window.title("Инструкция")
            help_window.geometry("400x300")
            help_window.grab_set()
            help_window.transient(self.root)

            # Создаем текстовое поле с прокруткой
            text_frame = ttk.Frame(help_window)
            text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            # Text - многострочное текстовое поле
            text_widget = tk.Text(text_frame, wrap=tk.WORD, height=15)
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            # Scrollbar - полоса прокрутки
            scrollbar = ttk.Scrollbar(text_frame, command=text_widget.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            text_widget.config(yscrollcommand=scrollbar.set)

            help_text = """ИНСТРУКЦИЯ ПО ИСПОЛЬЗОВАНИЮ

1. ВЫБОР РЕЖИМА:
   - Секундомер: отсчитывает время вперед от 0
   - Таймер: отсчитывает время назад от установленного значения

2. УПРАВЛЕНИЕ:
   - Старт: начать отсчет
   - Пауза: приостановить отсчет
   - Сброс: обнулить и остановить

3. НАСТРОЙКА ТАЙМЕРА:
   - Установите часы, минуты, секунды
   - Нажмите "Старт"

4. МЕНЮ:
   - Файл: информация о программе и выход
   - Настройки: изменение размеров окна
   - Помощь: эта инструкция

5. ГОРЯЧИЕ КЛАВИШИ:
   - Пробел: Старт/Пауза
   - R: Сброс
   - F11: Полный экран
   - Esc: Выход из полного экрана"""
            text_widget.insert("1.0", help_text)
            text_widget.config(state=tk.DISABLED)  # Только для чтения
            ttk.Button(help_window, text="Закрыть",
                       command=help_window.destroy).pack(pady=10)

        except Exception as e:
            self._handle_error(f"Ошибка открытия справки: {e}")

    def on_closing(self): #Обрабатывает закрытие окна.

        try: # Останавливаем отсчет если он идет
            if self.running:
                self.running = False
                if self.thread and self.thread.is_alive():
                    self.thread.join(timeout=1)  # Ждем завершения потока
            self.root.destroy()

        except Exception as e: # Если произошла ошибка при закрытии, все равно закрываем
            print(f"Ошибка при закрытии: {e}")
            self.root.destroy()

    # ОБРАБОТКА ОШИБОК
    def _handle_error(self, message):
        # Вместо выхода из программы, показываем сообщение об ошибке и продолжаем работу.
        try:
            self.status_label.config(text=f"Ошибка: {message}", foreground="red")
            print(f"ОШИБКА: {message}")
            # Восстанавливаем нормальное состояние
            self.running = False
            self.start_button.config(state=tk.NORMAL)
            self.pause_button.config(state=tk.DISABLED)
        except Exception as e:
            # Если даже обработка ошибки вызвала ошибку
            print(f"КРИТИЧЕСКАЯ ОШИБКА: {e}")

# ЗАПУСК ПРОГРАММЫ
def main():
    try:
        # Создаем главное окно приложения
        root = tk.Tk()
        # Создаем экземпляр нашего приложения и передаем окно в конструктор класса
        app = TimerStopwatchApp(root)
        # Запускаем главный цикл обработки событий
        root.mainloop()
    except Exception as e:
        print(f"НЕУСТРАНИМАЯ ОШИБКА ПРИ ЗАПУСКЕ: {e}")
        print("Программа не может быть запущена.")
        input("Нажмите Enter для выхода...")

# ТОЧКА ВХОДА В ПРОГРАММУ
if __name__ == "__main__":
    main()