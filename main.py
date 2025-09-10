from src.hh_api import HHVacancyAPI
from src.file_json import JSONVacancyStorage
from src.views import VacancyManager


def user_interaction():
    """Функция для взаимодействия с пользователем через консоль"""

    api = HHVacancyAPI()
    storage = JSONVacancyStorage()
    manager = VacancyManager(api, storage)

    print("Добро пожаловать в систему работы с вакансиями!")
    print("=" * 50)

    while True:
        print("\nМеню:")
        print("1. Поиск вакансий на hh.ru")
        print("2. Показать топ N вакансий по зарплате")
        print("3. Поиск вакансий по ключевому слову в описании")
        print("4. Показать все сохраненные вакансии")
        print("5. Очистить базу вакансий")
        print("6. Выход")

        choice = input("\nВыберите действие (1-6): ").strip()

        if choice == '1':
            search_query = input("Введите поисковый запрос: ").strip()
            if search_query:
                count = input("Сколько вакансий получить (по умолчанию 100): ").strip()
                count = int(count) if count.isdigit() else 100
                manager.fetch_and_save_vacancies(search_query, count)
            else:
                print("Запрос не может быть пустым!")

        elif choice == '2':
            try:
                n = int(input("Сколько топ вакансий показать: ").strip())
                top_vacancies = manager.get_top_vacancies(n)
                print(f"\nТоп {n} вакансий по зарплате:")
                manager.display_vacancies(top_vacancies)
            except ValueError:
                print("Пожалуйста, введите число!")

        elif choice == '3':
            keyword = input("Введите ключевое слово для поиска: ").strip()
            if keyword:
                keyword_vacancies = manager.get_vacancies_with_keyword(keyword)
                print(f"\nВакансии с ключевым словом '{keyword}':")
                manager.display_vacancies(keyword_vacancies)
            else:
                print("Ключевое слово не может быть пустым!")

        elif choice == '4':
            all_vacancies = storage.get_vacancies()
            print(f"\nВсе сохраненные вакансии ({len(all_vacancies)}):")
            manager.display_vacancies(all_vacancies)

        elif choice == '5':
            confirm = input("Вы уверены, что хотите очистить базу? (y/n): ").strip().lower()
            if confirm == 'y':
                storage.clear()
                print("База вакансий очищена!")

        elif choice == '6':
            print("До свидания!")
            break

        else:
            print("Неверный выбор! Пожалуйста, выберите от 1 до 6.")


if __name__ == "__main__":
    user_interaction()
