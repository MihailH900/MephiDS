import csv

filepath = '../data/processed/BoardingDataRes.csv'

files = [
    '../data/processed/BoardingDataRes.csv',
    '../data/processed/BoardingPassRes.csv',
    '../data/processed/flights_from_xml.csv',
    '../data/processed/frequencyFlyerForum.csv',
    '../data/processed/frequencyFlyerForum_LoyalityProgramms.csv',
    '../data/processed/Sirena-export-fixed.csv',
    '../data/processed/SkyTeam_Exchange.csv',
    '../data/processed/Skyteam_Timetable.csv',
]

files2 = [
    '../data/processed/frequencyFlyerForum.csv',
    '../data/processed/frequencyFlyerForum_LoyalityProgramms.csv',
    '../data/processed/Sirena-export-fixed.csv',
    '../data/processed/SkyTeam_Exchange.csv'
]

# удаление пустого первого столбца
'''
for file_path in files2:
    # Читаем файл
    with open(file_path, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)
        rows = list(reader)

    # Удаляем первый столбец из каждой строки
    rows_without_first = [row[1:] for row in rows if row]

    # Перезаписываем файл
    with open(file_path, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerows(rows_without_first)
'''

# отрисовка заголовков
'''
for file_path in files:
    with open(file_path, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)
        header = next(reader)
        print(f"\n{file_path}\n{header}")
'''

# отрисовка первых 5-ти строк
'''
with open(filepath, 'r', encoding='utf-8') as file:
    reader = csv.reader(file)
    for i, row in enumerate(reader):
        print(row)
        if i == 4:
            break
'''

# отрисовка первых 5-ти строк во всех файлах и их названий
for file_path in files:
    with open(file_path, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)
        print(f"\n{file_path}\n")
        for i, row in enumerate(reader):
            print(row)
            if i == 4:
                break

# отчистка пустых строк
'''
cleaned_data = []
with open(filepath, 'r', encoding='utf-8') as file:
    reader = csv.reader(file)
    for row in reader:
        if row and any(field != '' for field in row):
            cleaned_data.append(row)

with open(filepath, 'w', newline='') as file:
    writer = csv.writer(file)
    writer.writerows(cleaned_data)
'''

# замена формата дат
'''
months = {'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04', 'May': '05', 'Jun': '06',
          'Jul': '07', 'Aug': '08', 'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'}

with open('../data/processed/Skyteam_Timetable.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)
    rows = list(reader)

validity_idx = headers.index('Validity')

for row in rows:
    start, end = row[validity_idx].split(' - ')
    d1, m1 = start.split()
    d2, m2 = end.split()
    y1 = '2018' if m1 == 'Jan' else '2017'
    y2 = '2018' if m2 == 'Jan' else '2017'
    row[validity_idx] = f"{y1}-{months[m1]}-{d1.zfill(2)} - {y2}-{months[m2]}-{d2.zfill(2)}"

with open('../data/processed/Skyteam_Timetable.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows)
'''

# замена формата дат v2
'''
months = {'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04', 'May': '05', 'Jun': '06',
          'Jul': '07', 'Aug': '08', 'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'}

with open('../data/processed/Skyteam_Timetable.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)
    rows = list(reader)

validity_idx = headers.index('Validity')

for row in rows:
    try:
        start, end = row[validity_idx].split(' - ')
        d1, m1 = start.split()
        d2, m2 = end.split()
        row[validity_idx] = f"{months[m1]}-{d1.zfill(2)} - {months[m2]}-{d2.zfill(2)}"
    except:
        pass  # Оставляем значение без изменений

with open('../data/processed/Skyteam_Timetable.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows)
'''

# замена пустых значений на None
'''
with open('../data/processed/frequencyFlyerForum.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)
    rows = list(reader)

for row in rows:
    row[1] = row[1] if row[1] else 'None'  # First name
    row[2] = row[2] if row[2] else 'None'  # Last name
    row[3] = row[3] if row[3] else 'None'  # Sex

with open('../data/processed/frequencyFlyerForum.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows)
'''

# удаление пробела в начале
'''
with open('../data/processed/frequencyFlyerForum_LoyalityProgramms.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)
    rows = list(reader)

for row in rows:
    row[3] = row[3][1:]  # Удаляет первый символ

with open('../data/processed/frequencyFlyerForum_LoyalityProgramms.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows)
'''

# замена пустых ячеек и ячеек с N/A на None
'''
with open('../data/processed/Sirena-export-fixed.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)
    rows = list(reader)

for row in rows:
    for i in range(len(row)):
        if row[i] == '' or row[i] == 'N/A':
            row[i] = 'None'

with open('../data/processed/Sirena-export-fixed.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows)
'''

# замена кириллицы на латиницу
'''
translit = {
    'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Е': 'E', 'Ё': 'E',
    'Ж': 'ZH', 'З': 'Z', 'И': 'I', 'Й': 'I', 'К': 'K', 'Л': 'L', 'М': 'M',
    'Н': 'N', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'У': 'U',
    'Ф': 'F', 'Х': 'KH', 'Ц': 'TS', 'Ч': 'CH', 'Ш': 'SH', 'Щ': 'SHCH',
    'Ъ': '', 'Ы': 'Y', 'Ь': '', 'Э': 'E', 'Ю': 'IU', 'Я': 'IA', ' ': ' '
}

with open('../data/processed/Sirena-export-fixed.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)
    rows = list(reader)

for row in rows:
    result = ''
    for char in row[0]:
        result += translit.get(char, char)
    row[0] = result

with open('../data/processed/Sirena-export-fixed.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows)
'''