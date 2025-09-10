import json
import os
from unittest.mock import Mock, patch
from src.file_json import JSONVacancyStorage


class TestJSONVacancyStorage:
    """Тесты для класса JSONVacancyStorage"""

    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.test_filename = 'test_vacancies.json'
        self.storage = JSONVacancyStorage(self.test_filename)
        self.storage.clear()  # Очищаем файл перед каждым тестом

    def teardown_method(self):
        """Очистка после каждого теста"""
        if os.path.exists(self.test_filename):
            os.remove(self.test_filename)

    def test_file_creation(self):
        """Тест создания файла при инициализации"""
        assert os.path.exists(self.test_filename)

        with open(self.test_filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
            assert data == []

    def test_add_vacancy(self):
        """Тест добавления вакансии"""
        mock_vacancy = Mock()
        mock_vacancy.to_dict.return_value = {
            'title': 'Test Vacancy',
            'url': 'http://test.com',
            'salary': {'from': 100000, 'to': 150000},
            'description': 'Test description',
            'requirements': 'Test requirements'
        }

        self.storage.add_vacancy(mock_vacancy)

        vacancies = self.storage.get_vacancies()
        assert len(vacancies) == 1
        assert vacancies[0].title == 'Test Vacancy'

    def test_get_vacancies_empty(self):
        """Тест получения вакансий из пустого файла"""
        vacancies = self.storage.get_vacancies()
        assert vacancies == []

    def test_get_vacancies_with_keyword(self):
        """Тест фильтрации по ключевому слову"""
        vacancy1 = Mock()
        vacancy1.to_dict.return_value = {
            'title': 'Python Developer',
            'url': 'http://test1.com',
            'salary': {'from': 100000, 'to': 150000},
            'description': 'Python development',
            'requirements': 'Python experience'
        }

        vacancy2 = Mock()
        vacancy2.to_dict.return_value = {
            'title': 'Java Developer',
            'url': 'http://test2.com',
            'salary': {'from': 90000, 'to': 120000},
            'description': 'Java development',
            'requirements': 'Java experience'
        }

        self.storage.add_vacancy(vacancy1)
        self.storage.add_vacancy(vacancy2)

        python_vacancies = self.storage.get_vacancies(keyword='python')
        assert len(python_vacancies) == 1
        assert python_vacancies[0].title == 'Python Developer'

    def test_get_vacancies_with_min_salary(self):
        """Тест фильтрации по минимальной зарплате"""
        vacancy1 = Mock()
        vacancy1.to_dict.return_value = {
            'title': 'High Salary',
            'url': 'http://test1.com',
            'salary': {'from': 200000, 'to': 250000},
            'description': 'High pay',
            'requirements': 'Experience'
        }

        vacancy2 = Mock()
        vacancy2.to_dict.return_value = {
            'title': 'Low Salary',
            'url': 'http://test2.com',
            'salary': {'from': 50000, 'to': 70000},
            'description': 'Low pay',
            'requirements': 'Experience'
        }

        self.storage.add_vacancy(vacancy1)
        self.storage.add_vacancy(vacancy2)

        high_salary_vacancies = self.storage.get_vacancies(min_salary=100000)
        assert len(high_salary_vacancies) == 1
        assert high_salary_vacancies[0].title == 'High Salary'

    def test_delete_vacancy(self):
        """Тест удаления вакансии"""
        vacancy = Mock()
        vacancy.to_dict.return_value = {
            'title': 'Test Vacancy',
            'url': 'http://test.com',
            'salary': {'from': 100000, 'to': 150000},
            'description': 'Test',
            'requirements': 'Test'
        }
        vacancy.url = 'http://test.com'

        self.storage.add_vacancy(vacancy)
        assert len(self.storage.get_vacancies()) == 1

        self.storage.delete_vacancy(vacancy)
        assert len(self.storage.get_vacancies()) == 0

    def test_clear_storage(self):
        """Тест очистки хранилища"""
        vacancy = Mock()
        vacancy.to_dict.return_value = {
            'title': 'Test Vacancy',
            'url': 'http://test.com',
            'salary': {'from': 100000, 'to': 150000},
            'description': 'Test',
            'requirements': 'Test'
        }

        self.storage.add_vacancy(vacancy)
        assert len(self.storage.get_vacancies()) == 1

        self.storage.clear()
        assert len(self.storage.get_vacancies()) == 0

    def test_load_vacancies_file_not_found(self):
        """Тест загрузки при отсутствующем файле"""
        os.remove(self.test_filename)
        storage = JSONVacancyStorage(self.test_filename)

        vacancies = storage.get_vacancies()
        assert vacancies == []

    @patch('src.file_json.json.load')
    def test_load_vacancies_json_decode_error(self, mock_json_load):
        """Тест обработки ошибки декодирования JSON"""
        mock_json_load.side_effect = json.JSONDecodeError("Error", "test", 0)

        vacancies = self.storage.get_vacancies()
        assert vacancies == []

    def test_save_and_load_vacancies(self):
        """Тест сохранения и загрузки вакансий"""
        vacancy1 = Mock()
        vacancy1.to_dict.return_value = {
            'title': 'Vacancy 1',
            'url': 'http://test1.com',
            'salary': {'from': 100000, 'to': 150000},
            'description': 'Desc 1',
            'requirements': 'Req 1'
        }

        vacancy2 = Mock()
        vacancy2.to_dict.return_value = {
            'title': 'Vacancy 2',
            'url': 'http://test2.com',
            'salary': {'from': 80000, 'to': 120000},
            'description': 'Desc 2',
            'requirements': 'Req 2'
        }

        self.storage.add_vacancy(vacancy1)
        self.storage.add_vacancy(vacancy2)

        new_storage = JSONVacancyStorage(self.test_filename)
        vacancies = new_storage.get_vacancies()

        assert len(vacancies) == 2
        assert vacancies[0].title == 'Vacancy 1'
        assert vacancies[1].title == 'Vacancy 2'
