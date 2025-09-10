
from typing import List
from src.hh_api import Vacancy, VacancyAPI
from src.file_json import VacancyStorage


class VacancyManager:
    """Класс для управления вакансиями"""

    def __init__(self, api: VacancyAPI, storage: VacancyStorage):
        self.api = api
        self.storage = storage

    def fetch_and_save_vacancies(self, search_query: str, count: int = 100):
        """Получение вакансий из API и сохранение в хранилище"""
        print(f"Получение вакансий по запросу: {search_query}")

        if not self.api.connect():
            print("Ошибка подключения к API")
            return

        vacancies_data = self.api.get_vacancies(search_query, per_page=count)

        for vacancy_data in vacancies_data:
            vacancy = Vacancy.from_hh_data(vacancy_data)
            self.storage.add_vacancy(vacancy)

        print(f"Получено и сохранено {len(vacancies_data)} вакансий")

    def get_top_vacancies(self, n: int) -> List[Vacancy]:
        """Получение топ N вакансий по зарплате"""
        vacancies = self.storage.get_vacancies()
        vacancies_with_salary = [v for v in vacancies if v.avg_salary > 0]
        sorted_vacancies = sorted(vacancies_with_salary, reverse=True)
        return sorted_vacancies[:n]

    def get_vacancies_with_keyword(self, keyword: str) -> List[Vacancy]:
        """Получение вакансий с ключевым словом в описании"""
        return self.storage.get_vacancies(keyword=keyword)

    def display_vacancies(self, vacancies: List[Vacancy]):
        """Отображение вакансий"""
        if not vacancies:
            print("Вакансии не найдены")
            return

        for i, vacancy in enumerate(vacancies, 1):
            print(f"\n--- Вакансия {i} ---")
            print(vacancy)
            print("-" * 50)
