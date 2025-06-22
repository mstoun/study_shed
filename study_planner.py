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
