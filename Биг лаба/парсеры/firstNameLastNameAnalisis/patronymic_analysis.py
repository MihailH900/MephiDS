# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np
import io

df_boarding_data = pd.read_csv('../data/processed/BoardingDataRes.csv')
df_boarding_pass = pd.read_csv('../data/processed/BoardingPassRes.csv')
df_flights_xml = pd.read_csv('../data/processed/flights_from_xml.csv')
df_forum = pd.read_csv('../data/processed/frequencyFlyerForum.csv')
df_sirena = pd.read_csv('../data/processed/Sirena-export-fixed.csv')

# 1: Извлечение и нормализация ФИО из всех источников

def get_patronymic_initial(p_str):
    if pd.notna(p_str) and isinstance(p_str, str) and p_str.strip():
        return p_str.strip().upper()[0]
    return None

# Список для сбора обработанных DataFrame
processed_dfs = []

# 1. BoardingDataRes.csv
df1 = df_boarding_data.copy()
df1 = df1.rename(columns={
    'PassengerFirstName': 'first_name',
    'PassengerLastName': 'last_name'
})
df1['patronymic_initial'] = df1['PassengerSecondName'].apply(get_patronymic_initial)
processed_dfs.append(df1[['first_name', 'last_name', 'patronymic_initial']])

# 2. Sirena-export-fixed.csv
df2 = df_sirena.copy()
parts = df2['PaxName'].str.split(n=2, expand=True)
df2['last_name'] = parts[0]
df2['first_name'] = parts[1]
df2['patronymic_initial'] = parts[2].apply(get_patronymic_initial)
processed_dfs.append(df2[['first_name', 'last_name', 'patronymic_initial']])

# 3. BoardingPassRes.csv
df3 = df_boarding_pass.copy()
parts = df3['name'].str.split(expand=True)
df3['first_name'] = None
df3['last_name'] = None
df3['patronymic_initial'] = None

# Случай 1: есть отчество (3 части)
mask_3_parts = parts[2].notna()
df3.loc[mask_3_parts, 'first_name'] = parts.loc[mask_3_parts, 0]
df3.loc[mask_3_parts, 'last_name'] = parts.loc[mask_3_parts, 2]
df3.loc[mask_3_parts, 'patronymic_initial'] = parts.loc[mask_3_parts, 1].str[0] # Берем первую букву

# Случай 2: нет отчества (2 части)
mask_2_parts = parts[2].isna() & parts[1].notna()
df3.loc[mask_2_parts, 'first_name'] = parts.loc[mask_2_parts, 0]
df3.loc[mask_2_parts, 'last_name'] = parts.loc[mask_2_parts, 1]
processed_dfs.append(df3[['first_name', 'last_name', 'patronymic_initial']])

# 4. flights_from_xml.csv
df4 = df_flights_xml.copy()
df4 = df4.rename(columns={'first_name': 'first_name', 'last_name': 'last_name'})
df4['patronymic_initial'] = None
processed_dfs.append(df4[['first_name', 'last_name', 'patronymic_initial']])

# 5. frequencyFlyerForum.csv
df5 = df_forum.copy()
df5 = df5.rename(columns={'First name': 'first_name', 'Last name': 'last_name'})
df5['patronymic_initial'] = None
processed_dfs.append(df5[['first_name', 'last_name', 'patronymic_initial']])

# Объединение всех данных в один DataFrame
df_all = pd.concat(processed_dfs, ignore_index=True)

df_all.dropna(subset=['first_name', 'last_name'], inplace=True)
df_all['first_name'] = df_all['first_name'].str.upper()
df_all['last_name'] = df_all['last_name'].str.upper()

# 2: Анализ собранных данных

df_unique_records = df_all.drop_duplicates().reset_index(drop=True)
grouped_by_name = df_unique_records.groupby(['first_name', 'last_name'])['patronymic_initial'].unique()

# Функция для подсчета реальных отчеств
def count_actual_patronymics(initials_list):
    return len([initial for initial in initials_list if initial is not None])

patronymic_counts = grouped_by_name.apply(count_actual_patronymics)
ambiguous_names = patronymic_counts[patronymic_counts > 1]

# 3: Вывод статистики и заключение ---

total_unique_fn_ln_pairs = len(grouped_by_name)
ambiguous_pairs_count = len(ambiguous_names)

print("--- Результаты анализа неоднозначности ФИО ---")
print(f"\n1. Общая статистика:")
print(f"   - Собрано уникальных записей (Имя, Фамилия, Отчество): {len(df_unique_records)}")
print(f"   - Найдено уникальных пар (Имя, Фамилия): {total_unique_fn_ln_pairs}")
print(f"   - Из них имеют несколько разных отчеств (конфликты): {ambiguous_pairs_count}")

if total_unique_fn_ln_pairs > 0:
    percentage_ambiguous = (ambiguous_pairs_count / total_unique_fn_ln_pairs) * 100
    print(f"   - Процент неоднозначных пар Имя-Фамилия: {percentage_ambiguous:.2f}%")

#print("\n2. Список конфликтных имен (полные тезки с разными отчествами):")
#if ambiguous_pairs_count > 0:
#    for (fname, lname), initials in grouped_by_name[ambiguous_names.index].items():
#        actual_initials = [i for i in initials if i is not None]
#        print(f"   - {fname} {lname}: найдены отчества с инициалами {actual_initials}")
#else:
#    print("   - Конфликтных имен не найдено.")

print("\n--- ВЫВОД ---")
if ambiguous_pairs_count == 0:
    print("В ваших данных нет полных тезок с разными отчествами.")
elif percentage_ambiguous < 1.0:
    print("Найдены конфликты, но их очень мало (менее 1% от всех пар Имя-Фамилия).")
else:
    print("Обнаружено значительное количество полных тезок с разными отчествами.")
