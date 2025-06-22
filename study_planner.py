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