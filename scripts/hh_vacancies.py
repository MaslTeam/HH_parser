import requests
import json

name_vacancies = input('Введи ключевое слово для поиска: ')
print()
while True:
    try:
        kol_vo = int(input('Какое кол-во вакнсий нужно (от 1 до 20): '))
        print()
        if kol_vo <= 0:
            print('--------------------------------------- \n| Введите положительное число и не "0"| \n--------------------------------------- \n')
            continue
        break
    except:
        print('\n---------------------\n| Введи целое число | \n--------------------- \n')
        continue


params = {
    "text": name_vacancies,
    "limit": kol_vo
}

print('----------------\nЗагружаю данные... \n----------------\n')

response = requests.get("http://opendata.trudvsem.ru/api/v1/vacancies", params=params)
response = response.json()

name_job = {}

if response["results"]:
    count = 0
    for vacance in response["results"]["vacancies"]:
        number = f'  --{count}'
        name_job[vacance["vacancy"]["job-name"] + number] = {

                "salary": vacance["vacancy"]["salary"],
                "vac_url": vacance["vacancy"]["vac_url"],
                "requirements": vacance["vacancy"]["requirements"]
            
            }
        count += 1
    print(f'Найдено вакансий: {len(name_job)} из {kol_vo} проверь файл "response.json"\n')

    with open("response.json", mode="w", encoding="utf-8") as file:
        json.dump(name_job, file, indent=4, ensure_ascii=False)

else:
    print('Вакансий не найдено')