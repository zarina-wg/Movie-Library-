import json
import os
from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Личная кинотека")
        self.root.geometry("900x600")
        self.root.resizable(True, True)
        
        # Файл для хранения данных
        self.data_file = "movies.json"
        self.movies = []
        
        # Загрузка существующих данных
        self.load_data()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Обновление таблицы
        self.refresh_table()
    
    def create_widgets(self):
        # Рамка для ввода данных
        input_frame = LabelFrame(self.root, text="Добавление фильма", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Поля ввода
        # Название
        Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.title_entry = Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Жанр
        Label(input_frame, text="Жанр:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.genre_entry = Entry(input_frame, width=20)
        self.genre_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # Год выпуска
        Label(input_frame, text="Год выпуска:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.year_entry = Entry(input_frame, width=10)
        self.year_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Рейтинг
        Label(input_frame, text="Рейтинг (0-10):").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.rating_entry = Entry(input_frame, width=10)
        self.rating_entry.grid(row=1, column=3, padx=5, pady=5)
        
        # Кнопка добавления
        self.add_button = Button(input_frame, text="Добавить фильм", command=self.add_movie, 
                                 bg="green", fg="white", padx=20)
        self.add_button.grid(row=1, column=4, padx=20, pady=5)
        
        # Рамка для фильтрации
        filter_frame = LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        # Фильтр по жанру
        Label(filter_frame, text="Фильтр по жанру:").grid(row=0, column=0, padx=5, pady=5)
        self.genre_filter = Entry(filter_frame, width=20)
        self.genre_filter.grid(row=0, column=1, padx=5, pady=5)
        
        # Фильтр по году
        Label(filter_frame, text="Фильтр по году:").grid(row=0, column=2, padx=5, pady=5)
        self.year_filter = Entry(filter_frame, width=10)
        self.year_filter.grid(row=0, column=3, padx=5, pady=5)
        
        # Кнопка фильтрации
        self.filter_button = Button(filter_frame, text="Применить фильтр", command=self.apply_filter,
                                    bg="blue", fg="white")
        self.filter_button.grid(row=0, column=4, padx=10, pady=5)
        
        # Кнопка сброса фильтра
        self.reset_button = Button(filter_frame, text="Сбросить фильтр", command=self.reset_filter,
                                   bg="orange", fg="white")
        self.reset_button.grid(row=0, column=5, padx=10, pady=5)
        
        # Рамка для таблицы
        table_frame = Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Прокрутка
        scrollbar = Scrollbar(table_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Таблица для отображения фильмов
        self.tree = ttk.Treeview(table_frame, columns=("ID", "Title", "Genre", "Year", "Rating"), 
                                 show="headings", yscrollcommand=scrollbar.set)
        
        # Настройка колонок
        self.tree.heading("ID", text="ID")
        self.tree.heading("Title", text="Название")
        self.tree.heading("Genre", text="Жанр")
        self.tree.heading("Year", text="Год")
        self.tree.heading("Rating", text="Рейтинг")
        
        self.tree.column("ID", width=50)
        self.tree.column("Title", width=250)
        self.tree.column("Genre", width=150)
        self.tree.column("Year", width=100)
        self.tree.column("Rating", width=100)
        
        self.tree.pack(fill="both", expand=True)
        scrollbar.config(command=self.tree.yview)
        
        # Кнопка удаления
        self.delete_button = Button(self.root, text="Удалить выбранный фильм", 
                                    command=self.delete_movie, bg="red", fg="white", padx=20)
        self.delete_button.pack(pady=10)
        
        # Статус бар
        self.status_bar = Label(self.root, text="Готово", relief=SUNKEN, anchor=W)
        self.status_bar.pack(side=BOTTOM, fill=X)
    
    def validate_year(self, year):
        """Проверка года выпуска"""
        try:
            year_num = int(year)
            current_year = datetime.now().year
            if 1888 <= year_num <= current_year + 5:  # 1888 - первый фильм
                return True, year_num
            else:
                return False, None
        except ValueError:
            return False, None
    
    def validate_rating(self, rating):
        """Проверка рейтинга (0-10)"""
        try:
            rating_num = float(rating)
            if 0 <= rating_num <= 10:
                return True, rating_num
            else:
                return False, None
        except ValueError:
            return False, None
    
    def add_movie(self):
        """Добавление фильма в библиотеку"""
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year = self.year_entry.get().strip()
        rating = self.rating_entry.get().strip()
        
        # Проверка обязательных полей
        if not title or not genre:
            messagebox.showerror("Ошибка", "Название и жанр обязательны для заполнения!")
            return
        
        # Проверка года
        is_year_valid, year_num = self.validate_year(year)
        if not is_year_valid:
            messagebox.showerror("Ошибка", "Год должен быть числом от 1888 до текущего года + 5!")
            return
        
        # Проверка рейтинга
        is_rating_valid, rating_num = self.validate_rating(rating)
        if not is_rating_valid:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом от 0 до 10!")
            return
        
        # Создание фильма
        movie = {
            "id": len(self.movies) + 1,
            "title": title,
            "genre": genre,
            "year": year_num,
            "rating": rating_num
        }
        
        self.movies.append(movie)
        self.save_data()
        self.refresh_table()
        
        # Очистка полей
        self.title_entry.delete(0, END)
        self.genre_entry.delete(0, END)
        self.year_entry.delete(0, END)
        self.rating_entry.delete(0, END)
        
        self.status_bar.config(text=f"Фильм '{title}' успешно добавлен")
        messagebox.showinfo("Успех", f"Фильм '{title}' добавлен в библиотеку!")
    
    def delete_movie(self):
        """Удаление выбранного фильма"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите фильм для удаления!")
            return
        
        # Получение ID фильма
        item = self.tree.item(selected_item[0])
        movie_id = item['values'][0]
        
        # Подтверждение удаления
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот фильм?"):
            # Поиск и удаление фильма
            for i, movie in enumerate(self.movies):
                if movie['id'] == movie_id:
                    deleted_movie = self.movies.pop(i)
                    # Перенумерация ID
                    for j, m in enumerate(self.movies):
                        m['id'] = j + 1
                    break
            
            self.save_data()
            self.refresh_table()
            self.status_bar.config(text=f"Фильм удален")
            messagebox.showinfo("Успех", "Фильм удален из библиотеки!")
    
    def apply_filter(self):
        """Применение фильтрации"""
        genre_query = self.genre_filter.get().strip().lower()
        year_query = self.year_filter.get().strip()
        
        filtered_movies = self.movies.copy()
        
        # Фильтр по жанру
        if genre_query:
            filtered_movies = [m for m in filtered_movies if genre_query in m['genre'].lower()]
        
        # Фильтр по году
        if year_query:
            try:
                year_num = int(year_query)
                filtered_movies = [m for m in filtered_movies if m['year'] == year_num]
            except ValueError:
                messagebox.showerror("Ошибка", "Год для фильтрации должен быть числом!")
                return
        
        self.display_movies(filtered_movies)
        self.status_bar.config(text=f"Показано {len(filtered_movies)} из {len(self.movies)} фильмов")
    
    def reset_filter(self):
        """Сброс фильтрации"""
        self.genre_filter.delete(0, END)
        self.year_filter.delete(0, END)
        self.refresh_table()
        self.status_bar.config(text="Фильтр сброшен")
    
    def refresh_table(self):
        """Обновление таблицы со всеми фильмами"""
        self.display_movies(self.movies)
        self.status_bar.config(text=f"Всего фильмов: {len(self.movies)}")
    
    def display_movies(self, movies_list):
        """Отображение фильмов в таблице"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Добавление фильмов
        for movie in movies_list:
            self.tree.insert("", END, values=(
                movie['id'],
                movie['title'],
                movie['genre'],
                movie['year'],
                movie['rating']
            ))
    
    def save_data(self):
        """Сохранение данных в JSON файл"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.movies, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {str(e)}")
            return False
    
    def load_data(self):
        """Загрузка данных из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.movies = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {str(e)}")
                self.movies = []
        else:
            self.movies = []

def main():
    root = Tk()
    app = MovieLibrary(root)
    root.mainloop()

if __name__ == "__main__":
    main()