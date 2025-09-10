from abc import ABC, abstractmethod
import json
from typing import List
import os
from src.hh_api import Vacancy


class VacancyStorage(ABC):
    """Абстрактный класс для работы с хранилищем вакансий"""

    @abstractmethod
    def add_vacancy(self, vacancy: Vacancy):
        """Добавление вакансии в хранилище"""
        pass

    @abstractmethod
    def get_vacancies(self, **criteria) -> List[Vacancy]:
        """Получение вакансий по критериям"""
        pass

    @abstractmethod
    def delete_vacancy(self, vacancy: Vacancy):
        """Удаление вакансии из хранилища"""
        pass

    @abstractmethod
    def clear(self):
        """Очистка хранилища"""
        pass


class JSONVacancyStorage(VacancyStorage):
    """Класс для работы с JSON-файлом"""

    def __init__(self, filename: str = 'data/vacancies.json'):
        self.filename = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Создание файла, если он не существует"""
        if not os.path.exists(self.filename):
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump([], f)

    def add_vacancy(self, vacancy: Vacancy):
        """Добавление вакансии в JSON-файл"""
        vacancies = self._load_vacancies()
        vacancies.append(vacancy.to_dict())
        self._save_vacancies(vacancies)

    def get_vacancies(self, **criteria) -> List[Vacancy]:
        """Получение вакансий по критериям"""
        vacancies_data = self._load_vacancies()
        vacancies = [Vacancy.from_dict(data) for data in vacancies_data]

        if criteria:
            filtered_vacancies = []
            for vacancy in vacancies:
                match = True
                for key, value in criteria.items():
                    if key == 'keyword' and value:
                        if (value.lower() not in vacancy.description.lower() and value.lower()
                                not in vacancy.requirements.lower()):
                            match = False
                            break
                    elif key == 'min_salary' and value:
                        if vacancy.avg_salary < value:
                            match = False
                            break
                if match:
                    filtered_vacancies.append(vacancy)
            return filtered_vacancies

        return vacancies

    def delete_vacancy(self, vacancy: Vacancy):
        """Удаление вакансии из JSON-файла"""
        vacancies_data = self._load_vacancies()
        vacancies_data = [v for v in vacancies_data if v['url'] != vacancy.url]
        self._save_vacancies(vacancies_data)

    def clear(self):
        """Очистка JSON-файла"""
        self._save_vacancies([])

    def _load_vacancies(self) -> List[dict]:
        """Загрузка вакансий из файла"""
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_vacancies(self, vacancies: List[dict]):
        """Сохранение вакансий в файл"""
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(vacancies, f, ensure_ascii=False, indent=2)
