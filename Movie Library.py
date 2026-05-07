import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime


class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Личная кинотека")
        self.root.geometry("950x650")
        self.root.resizable(True, True)
        
        # Список фильмов
        self.movies = []
        self.filtered_movies = []
        
        # Доступные жанры для фильтрации
        self.genres = [
            "Боевик", "Комедия", "Драма", "Фантастика", "Ужасы", 
            "Триллер", "Мелодрама", "Детектив", "Приключения", 
            "Аниме", "Документальный", "Криминал", "Вестерн"
        ]
        
        # Загрузка данных из файла
        self.load_data()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Обновление таблицы
        self.refresh_table()
    
    def create_widgets(self):
        """Создание всех элементов интерфейса"""
        
        # === Левая панель: ввод данных ===
        input_frame = tk.LabelFrame(self.root, text="➕ Добавление нового фильма", 
                                     padx=15, pady=15, font=("Arial", 12, "bold"))
        input_frame.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.Y)
        
        # Поле: Название
        tk.Label(input_frame, text="Название фильма:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.entry_title = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.entry_title.grid(row=0, column=1, pady=8, padx=5)
        
        # Поле: Жанр (выпадающий список)
        tk.Label(input_frame, text="Жанр:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=8)
        self.entry_genre = ttk.Combobox(input_frame, values=self.genres, width=27, font=("Arial", 10))
        self.entry_genre.set("Выберите жанр")
        self.entry_genre.grid(row=1, column=1, pady=8, padx=5)
        
        # Поле: Год выпуска
        tk.Label(input_frame, text="Год выпуска:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=8)
        self.entry_year = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.entry_year.grid(row=2, column=1, pady=8, padx=5)
        
        # Поле: Рейтинг
        tk.Label(input_frame, text="Рейтинг (0-10):", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky=tk.W, pady=8)
        self.entry_rating = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.entry_rating.grid(row=3, column=1, pady=8, padx=5)
        
        # Кнопка "Добавить фильм"
        self.btn_add = tk.Button(input_frame, text="🎬 Добавить фильм", command=self.add_movie,
                                 bg="#4CAF50", fg="white", font=("Arial", 11, "bold"),
                                 padx=20, pady=8, cursor="hand2")
        self.btn_add.grid(row=4, column=0, columnspan=2, pady=20)
        
        # Разделитель
        separator = ttk.Separator(input_frame, orient='horizontal')
        separator.grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)
        
        # === Панель фильтрации ===
        filter_frame = tk.LabelFrame(input_frame, text="🔍 Фильтрация", 
                                      padx=10, pady=10, font=("Arial", 12, "bold"))
        filter_frame.grid(row=6, column=0, columnspan=2, pady=10, sticky="ew")
        
        # Фильтр по жанру
        tk.Label(filter_frame, text="Жанр:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.filter_genre = ttk.Combobox(filter_frame, values=["Все"] + self.genres, 
                                          width=20, font=("Arial", 10))
        self.filter_genre.set("Все")
        self.filter_genre.grid(row=0, column=1, pady=5, padx=5)
        
        # Фильтр по году
        tk.Label(filter_frame, text="Год выпуска:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.filter_year = tk.Entry(filter_frame, width=22, font=("Arial", 10))
        self.filter_year.grid(row=1, column=1, pady=5, padx=5)
        
        # Кнопка "Применить фильтр"
        self.btn_filter = tk.Button(filter_frame, text="🔍 Применить фильтр", command=self.apply_filter,
                                    bg="#2196F3", fg="white", font=("Arial", 10, "bold"), cursor="hand2")
        self.btn_filter.grid(row=2, column=0, columnspan=2, pady=10)
        
        # Кнопка "Сбросить фильтр"
        self.btn_reset = tk.Button(filter_frame, text="🗑 Сбросить фильтр", command=self.reset_filter,
                                   bg="#FF9800", fg="white", font=("Arial", 10, "bold"), cursor="hand2")
        self.btn_reset.grid(row=3, column=0, columnspan=2, pady=5)
        
        # === Правая панель: таблица фильмов ===
        table_frame = tk.Frame(self.root)
        table_frame.pack(side=tk.RIGHT, padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Заголовок таблицы
        tk.Label(table_frame, text="📽 Моя коллекция фильмов", font=("Arial", 14, "bold"), 
                 fg="#2c3e50").pack(pady=5)
        
        # Статистика
        self.stats_label = tk.Label(table_frame, text="", font=("Arial", 10), fg="#666")
        self.stats_label.pack()
        
        # Скроллбары
        scroll_y = tk.Scrollbar(table_frame, orient=tk.VERTICAL)
        scroll_x = tk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        
        # Таблица (Treeview)
        columns = ("Название", "Жанр", "Год", "Рейтинг", "Оценка")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                  yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        # Настройка заголовков
        self.tree.heading("Название", text="Название фильма")
        self.tree.heading("Жанр", text="Жанр")
        self.tree.heading("Год", text="Год выпуска")
        self.tree.heading("Рейтинг", text="Рейтинг")
        self.tree.heading("Оценка", text="Оценка")
        
        # Настройка ширины колонок
        self.tree.column("Название", width=280)
        self.tree.column("Жанр", width=120)
        self.tree.column("Год", width=80, anchor=tk.CENTER)
        self.tree.column("Рейтинг", width=80, anchor=tk.CENTER)
        self.tree.column("Оценка", width=100, anchor=tk.CENTER)
        
        # Упаковка скроллбаров
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        
        # Упаковка таблицы
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Кнопки управления
        btn_frame = tk.Frame(table_frame)
        btn_frame.pack(pady=10)
        
        self.btn_delete = tk.Button(btn_frame, text="❌ Удалить выбранный фильм", command=self.delete_movie,
                                    bg="#f44336", fg="white", font=("Arial", 10, "bold"),
                                    cursor="hand2", padx=15)
        self.btn_delete.pack(side=tk.LEFT, padx=5)
        
        self.btn_clear_all = tk.Button(btn_frame, text="🗑 Очистить всю коллекцию", command=self.clear_all,
                                       bg="#e91e63", fg="white", font=("Arial", 10, "bold"),
                                       cursor="hand2", padx=15)
        self.btn_clear_all.pack(side=tk.LEFT, padx=5)
        
        self.btn_stats = tk.Button(btn_frame, text="📊 Показать статистику", command=self.show_stats,
                                   bg="#9c27b0", fg="white", font=("Arial", 10, "bold"),
                                   cursor="hand2", padx=15)
        self.btn_stats.pack(side=tk.LEFT, padx=5)
    
    def add_movie(self):
        """Добавление нового фильма"""
        title = self.entry_title.get().strip()
        genre = self.entry_genre.get().strip()
        year = self.entry_year.get().strip()
        rating = self.entry_rating.get().strip()
        
        # Проверка на пустые поля
        if not title or not genre or not year or not rating:
            messagebox.showwarning("Предупреждение", "Пожалуйста, заполните все поля!")
            return
        
        # Проверка жанра
        if genre not in self.genres:
            messagebox.showerror("Ошибка", f"Выберите жанр из списка!")
            return
        
        # Проверка года
        try:
            year = int(year)
            current_year = datetime.now().year
            if year < 1888 or year > current_year + 2:  # 1888 - год первого фильма
                messagebox.showerror("Ошибка", f"Год должен быть между 1888 и {current_year + 2}!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть числом!")
            return
        
        # Проверка рейтинга
        try:
            rating = float(rating)
            if rating < 0 or rating > 10:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом от 0 до 10!")
            return
        
        # Определение текстовой оценки
        rating_text = self.get_rating_text(rating)
        
        # Добавление фильма
        movie = {
            "title": title,
            "genre": genre,
            "year": year,
            "rating": rating,
            "rating_text": rating_text
        }
        self.movies.append(movie)
        
        # Очистка полей
        self.entry_title.delete(0, tk.END)
        self.entry_genre.set("Выберите жанр")
        self.entry_year.delete(0, tk.END)
        self.entry_rating.delete(0, tk.END)
        
        # Сохранение и обновление
        self.save_data()
        self.refresh_table()
        
        messagebox.showinfo("Успех", f"Фильм \"{title}\" добавлен в коллекцию!")
    
    def get_rating_text(self, rating):
        """Возвращает текстовую оценку на основе рейтинга"""
        if rating >= 9:
            return "🌟 Шедевр"
        elif rating >= 8:
            return "👍 Отлично"
        elif rating >= 7:
            return "😊 Хорошо"
        elif rating >= 6:
            return "😐 Средне"
        elif rating >= 5:
            return "🤔 Так себе"
        else:
            return "👎 Плохо"
    
    def delete_movie(self):
        """Удаление выбранного фильма"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите фильм для удаления!")
            return
        
        item = self.tree.item(selected[0])
        title = item['values'][0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить фильм \"{title}\" из коллекции?"):
            index = self.tree.index(selected[0])
            if self.filtered_movies:
                movie_to_remove = self.filtered_movies[index]
                self.movies.remove(movie_to_remove)
            else:
                self.movies.pop(index)
            
            self.save_data()
            self.refresh_table()
            messagebox.showinfo("Успех", "Фильм удалён!")
    
    def clear_all(self):
        """Очистка всей коллекции"""
        if not self.movies:
            messagebox.showwarning("Предупреждение", "Коллекция уже пуста!")
            return
        
        if messagebox.askyesno("Подтверждение", "Вы действительно хотите удалить ВСЕ фильмы из коллекции?\nЭто действие нельзя отменить!"):
            self.movies = []
            self.save_data()
            self.refresh_table()
            messagebox.showinfo("Успех", "Коллекция очищена!")
    
    def apply_filter(self):
        """Применение фильтрации"""
        genre_filter = self.filter_genre.get()
        year_filter = self.filter_year.get().strip()
        
        self.filtered_movies = self.movies.copy()
        
        # Фильтр по жанру (если не "Все")
        if genre_filter and genre_filter != "Все":
            self.filtered_movies = [movie for movie in self.filtered_movies 
                                   if movie["genre"].lower() == genre_filter.lower()]
        
        # Фильтр по году
        if year_filter:
            try:
                year = int(year_filter)
                self.filtered_movies = [movie for movie in self.filtered_movies 
                                       if movie["year"] == year]
            except ValueError:
                messagebox.showerror("Ошибка", "Фильтр по году должен быть числом!")
                return
        
        self.display_movies(self.filtered_movies)
        self.update_stats()
    
    def reset_filter(self):
        """Сброс фильтрации"""
        self.filter_genre.set("Все")
        self.filter_year.delete(0, tk.END)
        self.filtered_movies = []
        self.display_movies(self.movies)
        self.update_stats()
    
    def display_movies(self, movies):
        """Отображение фильмов в таблице"""
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        # Заполнение таблицы
        for movie in movies:
            self.tree.insert("", tk.END, values=(
                movie["title"],
                movie["genre"],
                movie["year"],
                f"{movie['rating']:.1f}",
                movie["rating_text"]
            ))
    
    def refresh_table(self):
        """Обновление таблицы (с учётом фильтра)"""
        if self.filtered_movies:
            self.display_movies(self.filtered_movies)
        else:
            self.display_movies(self.movies)
        self.update_stats()
    
    def update_stats(self):
        """Обновление статистики"""
        total = len(self.movies)
        avg_rating = sum(m["rating"] for m in self.movies) / total if total > 0 else 0
        
        stats_text = f"📚 Всего фильмов: {total} | ⭐ Средний рейтинг: {avg_rating:.1f}"
        self.stats_label.config(text=stats_text)
    
    def show_stats(self):
        """Показ подробной статистики"""
        if not self.movies:
            messagebox.showinfo("Статистика", "Коллекция пуста. Добавьте несколько фильмов!")
            return
        
        total = len(self.movies)
        avg_rating = sum(m["rating"] for m in self.movies) / total
        max_rating = max(m["rating"] for m in self.movies)
        min_rating = min(m["rating"] for m in self.movies)
        
        # Статистика по жанрам
        genre_count = {}
        for movie in self.movies:
            genre = movie["genre"]
            genre_count[genre] = genre_count.get(genre, 0) + 1
        
        top_genre = max(genre_count, key=genre_count.get) if genre_count else "Нет"
        
        # Лучший фильм
        best_movie = max(self.movies, key=lambda x: x["rating"]) if self.movies else None
        
        stats = f"""
📊 СТАТИСТИКА КОЛЛЕКЦИИ
{'='*40}

📌 Общее количество фильмов: {total}
⭐ Средний рейтинг: {avg_rating:.2f}
🏆 Максимальный рейтинг: {max_rating:.1f}
📉 Минимальный рейтинг: {min_rating:.1f}

🎭 Самый популярный жанр: {top_genre} ({genre_count.get(top_genre, 0)} фильмов)

🏅 Лучший фильм: {best_movie['title']} (рейтинг: {best_movie['rating']:.1f})

📋 Распределение по жанрам:
"""
        for genre, count in sorted(genre_count.items(), key=lambda x: x[1], reverse=True):
            stats += f"   • {genre}: {count} фильм(ов)\n"
        
        messagebox.showinfo("Статистика коллекции", stats)
    
    def save_data(self):
        """Сохранение данных в JSON"""
        try:
            with open("movies.json", "w", encoding="utf-8") as file:
                json.dump(self.movies, file, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")
    
    def load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists("movies.json"):
            try:
                with open("movies.json", "r", encoding="utf-8") as file:
                    self.movies = json.load(file)
            except (json.JSONDecodeError, FileNotFoundError):
                self.movies = []
        else:
            self.movies = []


if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()
