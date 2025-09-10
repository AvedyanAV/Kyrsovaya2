from abc import ABC, abstractmethod
import requests
from typing import List, Dict


class VacancyAPI(ABC):
    """Абстрактный класс для работы с API сервиса вакансий"""

    @abstractmethod
    def connect(self):
        """Подключение к API"""
        pass

    @abstractmethod
    def get_vacancies(self, search_query: str, **kwargs) -> List[Dict]:
        """Получение вакансий по поисковому запросу"""
        pass


class HHVacancyAPI(VacancyAPI):
    """Класс для работы с API hh.ru"""

    BASE_URL = "https://api.hh.ru/vacancies"

    def connect(self):
        """Подключение к API hh.ru"""
        try:
            response = requests.get(self.BASE_URL, params={'text': 'test'})
            response.raise_for_status()
            return True
        except requests.RequestException:
            return False

    def get_vacancies(self, search_query: str, **kwargs) -> List[Dict]:
        """Получение вакансий с hh.ru"""
        params = {
            'text': search_query,
            'per_page': kwargs.get('per_page', 100),
            'page': kwargs.get('page', 0),
            'area': kwargs.get('area', 1),
            'only_with_salary': kwargs.get('only_with_salary', False)
        }

        try:
            response = requests.get(self.BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get('items', [])
        except requests.RequestException as e:
            print(f"Ошибка при получении вакансий: {e}")
            return []


class Vacancy:
    """Класс для представления вакансии"""

    def __init__(self, title: str, url: str, salary: dict, description: str, requirements: str = ""):
        self.title = self._validate_title(title)
        self.url = self._validate_url(url)
        self.salary = self._validate_salary(salary)
        self.description = self._validate_description(description)
        self.requirements = requirements

    def _validate_title(self, title: str) -> str:
        """Валидация названия вакансии"""
        if not title or not isinstance(title, str):
            return "Название не указано"
        return title.strip()

    def _validate_url(self, url: str) -> str:
        """Валидация URL"""
        if not url or not isinstance(url, str) or not url.startswith('http'):
            return "Ссылка не указана"
        return url

    def _validate_salary(self, salary: dict) -> dict:
        """Валидация и обработка зарплаты"""
        if not salary or not isinstance(salary, dict):
            return {"from": 0, "to": 0, "currency": "Не указана"}

        validated_salary = {
            "from": salary.get('from', 0) or 0,
            "to": salary.get('to', 0) or 0,
            "currency": salary.get('currency', 'Не указана') or 'Не указана'
        }

        return validated_salary

    def _validate_description(self, description: str) -> str:
        """Валидация описания"""
        if not description or not isinstance(description, str):
            return "Описание не указано"
        return description.strip()

    @property
    def avg_salary(self) -> float:
        """Средняя зарплата"""
        from_salary = self.salary['from'] or 0
        to_salary = self.salary['to'] or 0

        if from_salary and to_salary:
            return (from_salary + to_salary) / 2
        elif from_salary:
            return from_salary
        elif to_salary:
            return to_salary
        else:
            return 0

    def __str__(self):
        salary_info = f"{self.salary['from']} - {self.salary['to']} {self.salary['currency']}"
        return f"{self.title}\nЗарплата: {salary_info}\nСсылка: {self.url}\n"

    def __repr__(self):
        return f"Vacancy('{self.title}', '{self.url}')"

    def __eq__(self, other):
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary == other.avg_salary

    def __lt__(self, other):
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary < other.avg_salary

    def __le__(self, other):
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary <= other.avg_salary

    def __gt__(self, other):
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary > other.avg_salary

    def __ge__(self, other):
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary >= other.avg_salary

    def to_dict(self):
        """Преобразование в словарь для сериализации"""
        return {
            'title': self.title,
            'url': self.url,
            'salary': self.salary,
            'description': self.description,
            'requirements': self.requirements,
            'avg_salary': self.avg_salary
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Создание объекта из словаря"""
        return cls(
            title=data.get('title', ''),
            url=data.get('url', ''),
            salary=data.get('salary', {}),
            description=data.get('description', ''),
            requirements=data.get('requirements', '')
        )

    @classmethod
    def from_hh_data(cls, hh_data: dict):
        """Создание объекта из данных hh.ru"""
        salary = hh_data.get('salary') or {}
        return cls(
            title=hh_data.get('name', ''),
            url=hh_data.get('alternate_url', ''),
            salary=salary,
            description=hh_data.get('snippet', {}).get('responsibility', '') or '',
            requirements=hh_data.get('snippet', {}).get('requirement', '') or ''
        )
