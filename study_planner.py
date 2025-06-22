import datetime
import json
import os
from collections import defaultdict
import matplotlib.pyplot as plt
import numpy as np
from dateutil import parser


class StudyPlanner:
    def __init__(self, filename="study_data.json"):
        self.filename = filename
        self.subjects = {}  # {subject: {'hours': total_hours, 'priority': 1-5}}
        self.schedule = {}   # {date: {subject: hours}}
        self.deadlines = []  # [{'subject': name, 'task': description, 'date': datetime}]
        self.progress = defaultdict(list)  # {subject: [{'date': datetime, 'hours': value}]}
        self.load_data()

    
    def add_subject(self, subject, total_hours, priority=3):
        """Добавление нового предмета для изучения"""
        self.subjects[subject] = {
            'total_hours': total_hours,
            'priority': min(5, max(1, priority)),
            'completed_hours': 0
        }
        self.save_data()
        return self.subjects[subject]

    def add_deadline(self, subject, task, deadline_date):
        """Добавление дедлайна для предмета"""
        deadline = {
            'subject': subject,
            'task': task,
            'date': deadline_date.isoformat() if isinstance(deadline_date, datetime.datetime) else deadline_date,
            'completed': False
        }
        self.deadlines.append(deadline)
        self.save_data()
        return deadline

    def record_study_session(self, subject, hours, session_date=None):
        """Запись учебной сессии"""
        if subject not in self.subjects:
            raise ValueError(f"Предмет {subject} не найден")
        
        session_date = session_date or datetime.datetime.now()
        date_str = session_date.date().isoformat()
        
        # Обновляем прогресс
        self.progress[subject].append({
            'date': session_date.isoformat(),
            'hours': hours
        })
        
        # Обновляем общее количество часов
        self.subjects[subject]['completed_hours'] += hours
        
        # Обновляем расписание
        if date_str not in self.schedule:
            self.schedule[date_str] = {}
        
        if subject not in self.schedule[date_str]:
            self.schedule[date_str][subject] = 0
            
        self.schedule[date_str][subject] += hours
        self.save_data()
        
        return self.subjects[subject]

    def generate_schedule(self, start_date, end_date):
        """Генерация расписания на период"""
        schedule = {}
        current_date = start_date
        
        # Рассчитываем оставшиеся часы по предметам
        subject_weights = {}
        total_weight = 0
        for subject, data in self.subjects.items():
            remaining_hours = data['total_hours'] - data['completed_hours']
            if remaining_hours > 0:
                # Вес = приоритет * оставшиеся часы
                weight = data['priority'] * remaining_hours
                subject_weights[subject] = weight
                total_weight += weight
        
        if total_weight == 0:
            return {}
        
        # Распределяем время по дням
        days_count = (end_date - start_date).days + 1
        daily_hours = 4  # Целевое количество часов в день
        
        while current_date <= end_date:
            date_str = current_date.isoformat()
            schedule[date_str] = {}
            daily_remaining = daily_hours
            
            # Распределяем время по предметам с наибольшим весом
            for subject, weight in sorted(subject_weights.items(), 
                                         key=lambda x: x[1], reverse=True):
                if daily_remaining <= 0:
                    break
                    
                # Максимальное время на предмет в день (макс 2 часа)
                max_time = min(2, daily_remaining)
                allocated = min(max_time, weight / total_weight * daily_hours)
                
                if allocated > 0.25:  # Минимум 15 минут
                    schedule[date_str][subject] = round(allocated, 1)
                    daily_remaining -= allocated
                    
            current_date += datetime.timedelta(days=1)
        
        return schedule

    def get_upcoming_deadlines(self, days=7):
        """Получение ближайших дедлайнов"""
        now = datetime.datetime.now()
        cutoff = now + datetime.timedelta(days=days)
        upcoming = []
        
        for deadline in self.deadlines:
            deadline_date = parser.parse(deadline['date'])
            if not deadline['completed'] and now <= deadline_date <= cutoff:
                upcoming.append({
                    'subject': deadline['subject'],
                    'task': deadline['task'],
                    'date': deadline_date,
                    'days_left': (deadline_date - now).days
                })
        
        return sorted(upcoming, key=lambda x: x['date'])

    def get_study_progress(self):
        """Получение прогресса по всем предметам"""
        progress = {}
        for subject, data in self.subjects.items():
            completed = data['completed_hours']
            total = data['total_hours']
            progress[subject] = {
                'completed': completed,
                'remaining': total - completed,
                'percentage': min(100, round(completed / total * 100, 1)) if total > 0 else 0,
                'priority': data['priority']
            }
        return progress

    def plot_progress(self):
        """Визуализация прогресса"""
        progress = self.get_study_progress()
        if not progress:
            print("Нет данных для визуализации")
            return
        
        subjects = list(progress.keys())
        completed = [progress[s]['completed'] for s in subjects]
        remaining = [progress[s]['remaining'] for s in subjects]
        priorities = [progress[s]['priority'] for s in subjects]
        
        # Создаем цветовую схему на основе приоритетов
        colors = plt.cm.viridis(np.linspace(0, 1, 5))
        priority_colors = [colors[p-1] for p in priorities]
        
        # График прогресса
        plt.figure(figsize=(12, 6))
        
        plt.subplot(1, 2, 1)
        plt.bar(subjects, completed, color='lightgreen', label='Выполнено')
        plt.bar(subjects, remaining, bottom=completed, color='lightcoral', label='Осталось')
        plt.title('Прогресс по предметам')
        plt.ylabel('Часы')
        plt.xticks(rotation=15, ha='right')
        plt.legend()
        
        # Круговая диаграмма распределения времени
        plt.subplot(1, 2, 2)
        sizes = [sum(1 for s in subjects if progress[s]['priority'] == p) for p in range(1, 6)]
        labels = [f'Приоритет {p}' for p in range(1, 6)]
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors,
                startangle=90, wedgeprops={'edgecolor': 'w'})
        plt.title('Распределение по приоритетам')
        
        plt.tight_layout()
        plt.show()

    def plot_study_timeline(self, subject):
        """Визуализация прогресса по времени для предмета"""
        if subject not in self.progress or not self.progress[subject]:
            print(f"Нет данных по предмету {subject}")
            return
        
        sessions = sorted(self.progress[subject], key=lambda x: parser.parse(x['date']))
        dates = [parser.parse(s['date']).date() for s in sessions]
        hours = [s['hours'] for s in sessions]
        cumulative = np.cumsum(hours)
        
        # График прогресса
        plt.figure(figsize=(10, 6))
        
        # Гистограмма по сессиям
        plt.bar(dates, hours, color='skyblue', alpha=0.7, label='Часы за сессию')
        
        # Линия накопленного прогресса
        plt.plot(dates, cumulative, 'r-o', linewidth=2, markersize=5, label='Общий прогресс')
        
        # Цель
        if subject in self.subjects:
            total = self.subjects[subject]['total_hours']
            plt.axhline(y=total, color='g', linestyle='--', label=f'Цель: {total} часов')
        
        plt.title(f'Прогресс по предмету: {subject}')
        plt.xlabel('Дата')
        plt.ylabel('Часы')
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()
        plt.show()

    def save_data(self):
        """Сохранение данных в файл"""
        data = {
            'subjects': self.subjects,
            'schedule': self.schedule,
            'deadlines': self.deadlines,
            'progress': {k: v for k, v in self.progress.items()}
        }
        with open(self.filename, 'w') as f:
            json.dump(data, f, indent=2)

    def load_data(self):
        """Загрузка данных из файла"""
        if os.path.exists(self.filename):
            with open(self.filename) as f:
                data = json.load(f)
                self.subjects = data.get('subjects', {})
                self.schedule = data.get('schedule', {})
                self.deadlines = data.get('deadlines', [])
                
                # Конвертация прогресса
                self.progress = defaultdict(list)
                for subject, sessions in data.get('progress', {}).items():
                    self.progress[subject] = sessions


# Пример использования
if __name__ == "__main__":
    planner = StudyPlanner()
    
    # Добавляем предметы
    planner.add_subject("Математика", 40, priority=1)
    planner.add_subject("Физика", 30, priority=2)
    planner.add_subject("История", 20, priority=3)
    planner.add_subject("Английский", 25, priority=2)
    
    # Добавляем дедлайны
    next_week = datetime.datetime.now() + datetime.timedelta(days=7)
    planner.add_deadline("Математика", "Контрольная работа", next_week)
    
    # Регистрируем учебные сессии
    planner.record_study_session("Математика", 2.5)
    planner.record_study_session("Физика", 1.5)
    planner.record_study_session("История", 1.0)
    planner.record_study_session("Математика", 1.5, 
                               datetime.datetime.now() - datetime.timedelta(days=1))
    
    # Получаем прогресс
    progress = planner.get_study_progress()
    print("Прогресс по предметам:")
    for subject, data in progress.items():
        print(f"- {subject}: {data['completed']}/{data['completed'] + data['remaining']} часов ({data['percentage']}%)")
    
    # Ближайшие дедлайны
    print("\nБлижайшие дедлайны:")
    for deadline in planner.get_upcoming_deadlines():
        print(f"- {deadline['subject']}: {deadline['task']} ({deadline['days_left']} дней осталось)")
    
    # Генерация расписания
    start_date = datetime.datetime.now().date()
    end_date = start_date + datetime.timedelta(days=5)
    schedule = planner.generate_schedule(start_date, end_date)
    
    print("\nРекомендуемое расписание:")
    for date, subjects in schedule.items():
        print(f"\n{date}:")
        for subject, hours in subjects.items():
            print(f"  - {subject}: {hours} часов")
    
    # Визуализация
    planner.plot_progress()
    planner.plot_study_timeline("Математика")