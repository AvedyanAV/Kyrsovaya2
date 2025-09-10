from unittest.mock import Mock
from src.views import VacancyManager, Vacancy


class TestVacancyManager:
    """Тесты для класса VacancyManager"""

    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.mock_api = Mock()
        self.mock_storage = Mock()
        self.manager = VacancyManager(self.mock_api, self.mock_storage)

    def test_fetch_and_save_vacancies_success(self):
        """Тест успешного получения и сохранения вакансий"""
        self.mock_api.connect.return_value = True
        self.mock_api.get_vacancies.return_value = [
            {
                'name': 'Python Developer',
                'alternate_url': 'http://test1.com',
                'salary': {'from': 100000, 'to': 150000, 'currency': 'RUR'},
                'snippet': {'responsibility': 'Develop', 'requirement': 'Python'}
            },
            {
                'name': 'Java Developer',
                'alternate_url': 'http://test2.com',
                'salary': {'from': 90000, 'to': 120000, 'currency': 'RUR'},
                'snippet': {'responsibility': 'Develop', 'requirement': 'Java'}
            }
        ]

        self.manager.fetch_and_save_vacancies('python developer', 2)

        self.mock_api.connect.assert_called_once()
        self.mock_api.get_vacancies.assert_called_once_with('python developer', per_page=2)
        assert self.mock_storage.add_vacancy.call_count == 2

    def test_fetch_and_save_vacancies_api_connection_failed(self):
        """Тест неуспешного подключения к API"""
        self.mock_api.connect.return_value = False

        self.manager.fetch_and_save_vacancies('python')

        self.mock_api.connect.assert_called_once()
        self.mock_api.get_vacancies.assert_not_called()
        self.mock_storage.add_vacancy.assert_not_called()

    def test_get_top_vacancies(self):
        """Тест получения топ N вакансий по зарплате"""
        vacancy_high = Mock()
        vacancy_high.avg_salary = 200000
        vacancy_high.__lt__ = lambda self, other: self.avg_salary < other.avg_salary
        vacancy_high.__gt__ = lambda self, other: self.avg_salary > other.avg_salary

        vacancy_medium = Mock()
        vacancy_medium.avg_salary = 150000
        vacancy_medium.__lt__ = lambda self, other: self.avg_salary < other.avg_salary
        vacancy_medium.__gt__ = lambda self, other: self.avg_salary > other.avg_salary

        vacancy_low = Mock()
        vacancy_low.avg_salary = 100000
        vacancy_low.__lt__ = lambda self, other: self.avg_salary < other.avg_salary
        vacancy_low.__gt__ = lambda self, other: self.avg_salary > other.avg_salary

        self.mock_storage.get_vacancies.return_value = [vacancy_low, vacancy_high, vacancy_medium]

        top_vacancies = self.manager.get_top_vacancies(2)

        assert len(top_vacancies) == 2
        assert top_vacancies[0].avg_salary == 200000
        assert top_vacancies[1].avg_salary == 150000

    def test_get_top_vacancies_with_real_vacancies(self):
        """Тест получения топ N вакансий с использованием реальных объектов Vacancy"""
        vacancy_high = Vacancy(
            title='High Salary',
            url='http://test1.com',
            salary={'from': 200000, 'to': 250000, 'currency': 'RUR'},
            description='High pay job',
            requirements='Experience'
        )

        vacancy_medium = Vacancy(
            title='Medium Salary',
            url='http://test2.com',
            salary={'from': 150000, 'to': 180000, 'currency': 'RUR'},
            description='Medium pay job',
            requirements='Experience'
        )

        vacancy_low = Vacancy(
            title='Low Salary',
            url='http://test3.com',
            salary={'from': 80000, 'to': 100000, 'currency': 'RUR'},
            description='Low pay job',
            requirements='Experience'
        )

        self.mock_storage.get_vacancies.return_value = [vacancy_low, vacancy_high, vacancy_medium]

        top_vacancies = self.manager.get_top_vacancies(2)

        assert len(top_vacancies) == 2
        assert top_vacancies[0].avg_salary == 225000
        assert top_vacancies[1].avg_salary == 165000

    def test_get_top_vacancies_empty_storage(self):
        """Тест получения топ вакансий из пустого хранилища"""
        self.mock_storage.get_vacancies.return_value = []

        top_vacancies = self.manager.get_top_vacancies(5)

        assert top_vacancies == []

    def test_get_top_vacancies_no_vacancies_with_salary(self):
        """Тест получения топ вакансий когда нет вакансий с зарплатой"""
        vacancy1 = Mock()
        vacancy1.avg_salary = 0

        vacancy2 = Mock()
        vacancy2.avg_salary = 0

        self.mock_storage.get_vacancies.return_value = [vacancy1, vacancy2]

        top_vacancies = self.manager.get_top_vacancies(5)

        assert top_vacancies == []

    def test_get_vacancies_with_keyword(self):
        """Тест поиска вакансий по ключевому слову"""
        expected_vacancies = [Mock(), Mock()]
        self.mock_storage.get_vacancies.return_value = expected_vacancies

        result = self.manager.get_vacancies_with_keyword('python')

        self.mock_storage.get_vacancies.assert_called_once_with(keyword='python')
        assert result == expected_vacancies

    def test_display_vacancies_with_results(self, capsys):
        """Тест отображения вакансий (с результатами)"""
        mock_vacancy = Mock()
        mock_vacancy.__str__ = Mock(return_value="Test Vacancy\nSalary: 100000\n")

        vacancies = [mock_vacancy, mock_vacancy]

        self.manager.display_vacancies(vacancies)

        captured = capsys.readouterr()
        assert "Вакансия 1" in captured.out
        assert "Test Vacancy" in captured.out
        assert "Вакансия 2" in captured.out

    def test_display_vacancies_empty(self, capsys):
        """Тест отображения пустого списка вакансий"""
        self.manager.display_vacancies([])

        captured = capsys.readouterr()
        assert "Вакансии не найдены" in captured.out
