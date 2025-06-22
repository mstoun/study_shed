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
