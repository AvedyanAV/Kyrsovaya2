from unittest.mock import Mock, patch
import requests
from src.hh_api import HHVacancyAPI, Vacancy


class TestHHVacancyAPI:
    """Тесты для класса HHVacancyAPI"""

    @patch('src.hh_api.requests.get')
    def test_connect_success(self, mock_get):
        """Тест успешного подключения к API"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        api = HHVacancyAPI()
        result = api.connect()

        assert result is True
        mock_get.assert_called_once_with('https://api.hh.ru/vacancies', params={'text': 'test'})

    @patch('src.hh_api.requests.get')
    def test_connect_failure(self, mock_get):
        """Тест неуспешного подключения к API"""
        mock_get.side_effect = requests.RequestException("Connection error")

        api = HHVacancyAPI()
        result = api.connect()

        assert result is False

    @patch('src.hh_api.requests.get')
    def test_get_vacancies_success(self, mock_get):
        """Тест успешного получения вакансий"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'items': [{'name': 'Test Vacancy'}]}
        mock_get.return_value = mock_response

        api = HHVacancyAPI()
        vacancies = api.get_vacancies('python')

        assert len(vacancies) == 1
        assert vacancies[0]['name'] == 'Test Vacancy'
        mock_get.assert_called_once()

    @patch('src.hh_api.requests.get')
    def test_get_vacancies_failure(self, mock_get):
        """Тест неуспешного получения вакансий"""
        mock_get.side_effect = requests.RequestException("API error")

        api = HHVacancyAPI()
        vacancies = api.get_vacancies('python')

        assert vacancies == []


class TestVacancy:
    """Тесты для класса Vacancy"""

    def test_vacancy_creation_valid_data(self):
        """Тест создания вакансии с валидными данными"""
        vacancy = Vacancy(
            title='Python Developer',
            url='https://hh.ru/vacancy/123',
            salary={'from': 100000, 'to': 150000, 'currency': 'RUR'},
            description='Разработка на Python',
            requirements='Опыт работы 3 года'
        )

        assert vacancy.title == 'Python Developer'
        assert vacancy.url == 'https://hh.ru/vacancy/123'
        assert vacancy.salary['from'] == 100000
        assert vacancy.salary['to'] == 150000
        assert vacancy.description == 'Разработка на Python'
        assert vacancy.requirements == 'Опыт работы 3 года'

    def test_vacancy_creation_invalid_data(self):
        """Тест создания вакансии с невалидными данными"""
        vacancy = Vacancy(
            title='',
            url='invalid-url',
            salary=None,
            description=123,
            requirements=''
        )

        assert vacancy.title == 'Название не указано'
        assert vacancy.url == 'Ссылка не указана'
        assert vacancy.salary['from'] == 0
        assert vacancy.salary['to'] == 0
        assert vacancy.description == 'Описание не указано'

    def test_avg_salary_calculations(self):
        """Тест расчетов средней зарплаты"""
        vacancy1 = Vacancy('Test', 'http://test.com',
                           {'from': 100000, 'to': 150000, 'currency': 'RUR'}, 'desc')
        assert vacancy1.avg_salary == 125000

        vacancy2 = Vacancy('Test', 'http://test.com',
                           {'from': 100000, 'currency': 'RUR'}, 'desc')
        assert vacancy2.avg_salary == 100000

        vacancy3 = Vacancy('Test', 'http://test.com',
                           {'to': 150000, 'currency': 'RUR'}, 'desc')
        assert vacancy3.avg_salary == 150000

        vacancy4 = Vacancy('Test', 'http://test.com', {}, 'desc')
        assert vacancy4.avg_salary == 0

    def test_vacancy_comparison(self):
        """Тест сравнения вакансий по зарплате"""
        vacancy_low = Vacancy('Low', 'http://test.com',
                              {'from': 50000, 'to': 70000, 'currency': 'RUR'}, 'desc')
        vacancy_high = Vacancy('High', 'http://test.com',
                               {'from': 100000, 'to': 150000, 'currency': 'RUR'}, 'desc')

        assert vacancy_low < vacancy_high
        assert vacancy_high > vacancy_low
        assert vacancy_low != vacancy_high

    def test_from_hh_data_method(self):
        """Тест создания вакансии из данных hh.ru"""
        hh_data = {
            'name': 'Python Developer',
            'alternate_url': 'https://hh.ru/vacancy/123',
            'salary': {'from': 100000, 'to': 150000, 'currency': 'RUR'},
            'snippet': {
                'responsibility': 'Разработка приложений',
                'requirement': 'Знание Python'
            }
        }

        vacancy = Vacancy.from_hh_data(hh_data)

        assert vacancy.title == 'Python Developer'
        assert vacancy.url == 'https://hh.ru/vacancy/123'
        assert vacancy.salary['from'] == 100000
        assert vacancy.description == 'Разработка приложений'
        assert vacancy.requirements == 'Знание Python'

    def test_to_dict_method(self):
        """Тест преобразования вакансии в словарь"""
        vacancy = Vacancy(
            title='Test',
            url='http://test.com',
            salary={'from': 100000, 'to': 150000, 'currency': 'RUR'},
            description='Test description',
            requirements='Test requirements'
        )

        data = vacancy.to_dict()

        assert data['title'] == 'Test'
        assert data['url'] == 'http://test.com'
        assert data['salary']['from'] == 100000
        assert data['description'] == 'Test description'
        assert data['requirements'] == 'Test requirements'
        assert 'avg_salary' in data
