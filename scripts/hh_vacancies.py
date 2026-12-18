import requests
import json

name_vacancies = input()
kol_vo = int(input())

params = {
    "text": name_vacancies,
    "limit": kol_vo
}

response = requests.get("http://opendata.trudvsem.ru/api/v1/vacancies", params=params)
response = response.json()

name_job = []

if response["results"]:

    for vacance in response["results"]["vacancies"]:
        name_job  += [vacance["vacancy"]["job-name"]]

    with open("response.json", mode="w", encoding="utf-8") as file:
        json.dump(name_job, file, indent=4, ensure_ascii=False)

else:
    print('Вакансийне найдено, ВАСЯ')
