import pandas as pd
import numpy as np
from datetime import datetime
import re


class PassengerDataProcessor:
    def __init__(self):
        self.master_data = None

    def load_data(self):
        """Загрузка всех файлов"""
        print("Загрузка данных...")

        # Загрузка файлов
        self.boarding_data = pd.read_csv('data/BoardingDataRes_modified.csv')
        self.boarding_pass = pd.read_csv('data/BoardingPassRes_modified.csv')
        self.flight_xml = pd.read_csv('data/flight_from_xml_modified.csv')
        self.sirena = pd.read_csv('data/Sirena-export-fixed_modified.csv')

        print(f"BoardingData: {len(self.boarding_data)} записей")
        print(f"BoardingPass: {len(self.boarding_pass)} записей")
        print(f"Flight XML: {len(self.flight_xml)} записей")
        print(f"Sirena: {len(self.sirena)} записей")

    def standardize_columns(self):
        """Стандартизация названий столбцов"""
        print("Стандартизация столбцов...")

        # BoardingPassRes
        self.boarding_pass = self.boarding_pass.rename(columns={
            'sex': 'PassengerSex',
            'ticket_number': 'TicketNumber',
            'date': 'FlightDate',
            'time': 'FlightTime',
            'flight_number': 'FlightNumber'
        })

        # Flight XML
        self.flight_xml = self.flight_xml.rename(columns={
            'bonus_program': 'BonusProgram',
            'card_number': 'BonusCard',
            'date': 'FlightDate',
            'code': 'FlightNumber',
            'departure': 'Departure',
            'arrival': 'Destination'
        })

        # Sirena
        self.sirena = self.sirena.rename(columns={
            'PaxName': 'PassengerName',
            'PaxBirthDate': 'PassengerBirthDate',
            'Code  e-Ticket': 'TicketNumber',
            'TravelDoc': 'PassengerDocument',
            'TrvClsFare': 'FareClass',
            'AgentInfo': 'Agent'
        })

    def create_master_passenger_list(self):
        """Создание уникального списка пассажиров"""
        print("Создание мастер-списка пассажиров...")

        # Собираем все уникальные имена из всех источников
        all_names = set()

        # Из BoardingData
        names_bd = set(self.boarding_data['PassengerName'].dropna().unique())
        # Из BoardingPass
        names_bp = set(self.boarding_pass['PassengerName'].dropna().unique())
        # Из Flight XML
        names_fx = set(self.flight_xml['PassengerName'].dropna().unique())
        # Из Sirena
        names_sr = set(self.sirena['PassengerName'].dropna().unique())

        # Объединяем все имена
        all_names = names_bd.union(names_bp).union(names_fx).union(names_sr)

        print(f"Найдено {len(all_names)} уникальных пассажиров")

        # Создаем мастер-таблицу
        master_list = []

        for name in all_names:
            master_list.append({
                'PassengerName': name,
                'PassengerID': self._generate_passenger_id(name)
            })

        self.master_data = pd.DataFrame(master_list)
        print(f"Создана мастер-таблица из {len(self.master_data)} пассажиров")

    def _generate_passenger_id(self, name):
        """Генерация уникального ID для пассажира"""
        # Простая хэш-функция на основе имени
        return abs(hash(name)) % (10 ** 8)

    def enrich_with_personal_data(self):
        """Обогащение данными из всех источников"""
        print("Обогащение персональными данными...")

        # Создаем временные таблицы с лучшими данными по каждому пассажиру
        personal_data = []

        for _, passenger in self.master_data.iterrows():
            name = passenger['PassengerName']
            passenger_id = passenger['PassengerID']

            # Собираем все данные этого пассажира из всех источников
            passenger_data = self._get_all_passenger_data(name, passenger_id)
            personal_data.append(passenger_data)

        # Объединяем с мастер-таблицей
        personal_df = pd.DataFrame(personal_data)
        self.master_data = pd.merge(self.master_data, personal_df,
                                    on=['PassengerName', 'PassengerID'], how='left')

    def _get_all_passenger_data(self, name, passenger_id):
        """Сбор всех данных по конкретному пассажиру"""
        data = {
            'PassengerName': name,
            'PassengerID': passenger_id,
            'Sex': None,
            'BirthDate': None,
            'Documents': set(),
            'TicketNumbers': set(),
            'BookingCodes': set(),
            'Flights': [],
            'BonusPrograms': set(),
            'Agents': set(),
            'FirstFlight': None,
            'LastFlight': None,
            'FlightCount': 0
        }

        # Данные из BoardingData
        bd_records = self.boarding_data[self.boarding_data['PassengerName'] == name]
        for _, record in bd_records.iterrows():
            data['Sex'] = data['Sex'] or record.get('PassengerSex')
            data['BirthDate'] = data['BirthDate'] or record.get('PassengerBirthDate')
            if pd.notna(record.get('PassengerDocument')):
                data['Documents'].add(record['PassengerDocument'])
            if pd.notna(record.get('TicketNumber')):
                data['TicketNumbers'].add(str(record['TicketNumber']).split('.')[0])
            if pd.notna(record.get('BookingCode')):
                data['BookingCodes'].add(record['BookingCode'])

            # Информация о рейсе
            if pd.notna(record.get('FlightDate')):
                flight_info = {
                    'date': record['FlightDate'],
                    'number': record.get('FlightNumber'),
                    'destination': record.get('Destination'),
                    'source': 'BoardingData'
                }
                data['Flights'].append(flight_info)

        # Данные из BoardingPass
        bp_records = self.boarding_pass[self.boarding_pass['PassengerName'] == name]
        for _, record in bp_records.iterrows():
            data['Sex'] = data['Sex'] or record.get('PassengerSex')
            if pd.notna(record.get('TicketNumber')):
                data['TicketNumbers'].add(str(record['TicketNumber']).split('.')[0])

            if pd.notna(record.get('FlightDate')):
                flight_info = {
                    'date': record['FlightDate'],
                    'number': record.get('FlightNumber'),
                    'destination': record.get('destination'),
                    'departure': record.get('departure'),
                    'source': 'BoardingPass'
                }
                data['Flights'].append(flight_info)

        # Данные из Flight XML
        fx_records = self.flight_xml[self.flight_xml['PassengerName'] == name]
        for _, record in fx_records.iterrows():
            if pd.notna(record.get('BonusProgram')):
                data['BonusPrograms'].add(record['BonusProgram'])

            if pd.notna(record.get('FlightDate')):
                flight_info = {
                    'date': record['FlightDate'],
                    'number': record.get('FlightNumber'),
                    'destination': record.get('Destination'),
                    'departure': record.get('Departure'),
                    'fare': record.get('fare'),
                    'source': 'FlightXML'
                }
                data['Flights'].append(flight_info)

        # Данные из Sirena
        sr_records = self.sirena[self.sirena['PassengerName'] == name]
        for _, record in sr_records.iterrows():
            data['BirthDate'] = data['BirthDate'] or record.get('PassengerBirthDate')
            if pd.notna(record.get('PassengerDocument')):
                data['Documents'].add(str(record['PassengerDocument']))
            if pd.notna(record.get('TicketNumber')):
                data['TicketNumbers'].add(record['TicketNumber'])
            if pd.notna(record.get('Agent')):
                data['Agents'].add(record['Agent'])

            if pd.notna(record.get('DepartDate')):
                flight_info = {
                    'date': record['DepartDate'],
                    'number': record.get('FlightCodeSh'),
                    'destination': record.get('Dest'),
                    'departure': record.get('From'),
                    'fare_class': record.get('FareClass'),
                    'source': 'Sirena'
                }
                data['Flights'].append(flight_info)

        # Анализ дат полетов
        flight_dates = [f['date'] for f in data['Flights'] if f['date']]
        if flight_dates:
            try:
                sorted_dates = sorted([datetime.strptime(d, '%Y-%m-%d') for d in flight_dates])
                data['FirstFlight'] = sorted_dates[0].strftime('%Y-%m-%d')
                data['LastFlight'] = sorted_dates[-1].strftime('%Y-%m-%d')
                data['FlightCount'] = len(flight_dates)
            except:
                data['FlightCount'] = len(flight_dates)

        # Преобразуем множества в строки для DataFrame
        data['Documents'] = ';'.join(data['Documents']) if data['Documents'] else None
        data['TicketNumbers'] = ';'.join(data['TicketNumbers']) if data['TicketNumbers'] else None
        data['BookingCodes'] = ';'.join(data['BookingCodes']) if data['BookingCodes'] else None
        data['BonusPrograms'] = ';'.join(data['BonusPrograms']) if data['BonusPrograms'] else None
        data['Agents'] = ';'.join(data['Agents']) if data['Agents'] else None

        return data

    def calculate_risk_score(self):
        """Расчет рисков для каждого пассажира"""
        print("Расчет рисков...")

        risk_data = []

        for _, passenger in self.master_data.iterrows():
            risk_score = 0
            risk_flags = []

            # Флаг 1: Отсутствие даты рождения
            if pd.isna(passenger['BirthDate']):
                risk_score += 2
                risk_flags.append('NO_BIRTHDATE')

            # Флаг 2: Отсутствие документов
            if pd.isna(passenger['Documents']):
                risk_score += 3
                risk_flags.append('NO_DOCUMENTS')

            # Флаг 3: Много полетов за короткий период
            if passenger['FlightCount'] > 5:
                risk_score += passenger['FlightCount'] - 5
                risk_flags.append(f'HIGH_FLIGHT_COUNT_{passenger["FlightCount"]}')

            # Флаг 4: Несколько бонусных программ
            if passenger['BonusPrograms'] and len(passenger['BonusPrograms'].split(';')) > 1:
                risk_score += 2
                risk_flags.append('MULTIPLE_BONUS_PROGRAMS')

            # Флаг 5: Несколько агентов
            if passenger['Agents'] and len(passenger['Agents'].split(';')) > 2:
                risk_score += 1
                risk_flags.append('MULTIPLE_AGENTS')

            # Флаг 6: Несколько документов
            if passenger['Documents'] and len(passenger['Documents'].split(';')) > 1:
                risk_score += 3
                risk_flags.append('MULTIPLE_DOCUMENTS')

            risk_data.append({
                'PassengerID': passenger['PassengerID'],
                'RiskScore': risk_score,
                'RiskFlags': ';'.join(risk_flags) if risk_flags else 'CLEAN'
            })

        risk_df = pd.DataFrame(risk_data)
        self.master_data = pd.merge(self.master_data, risk_df, on='PassengerID', how='left')

    def generate_final_report(self):
        """Генерация финального отчета"""
        print("Генерация финального отчета...")

        # Выбираем ключевые колонки для финального отчета
        final_columns = [
            'PassengerID', 'PassengerName', 'Sex', 'BirthDate',
            'Documents', 'TicketNumbers', 'BookingCodes', 'BonusPrograms',
            'Agents', 'FirstFlight', 'LastFlight', 'FlightCount',
            'RiskScore', 'RiskFlags'
        ]

        final_report = self.master_data[final_columns].copy()

        # Сортируем по уровню риска
        final_report = final_report.sort_values('RiskScore', ascending=False)

        return final_report

    def process_all(self):
        """Полный процесс обработки"""
        self.load_data()
        self.standardize_columns()
        self.create_master_passenger_list()
        self.enrich_with_personal_data()
        self.calculate_risk_score()
        final_report = self.generate_final_report()

        print(f"\n=== РЕЗУЛЬТАТ ===")
        print(f"Обработано: {len(final_report)} уникальных пассажиров")
        print(f"Распределение рисков:")
        print(final_report['RiskScore'].value_counts().sort_index())

        # Топ-10 самых подозрительных
        print(f"\nТоп-10 самых подозрительных пассажиров:")
        top_risky = final_report.head(10)
        for _, p in top_risky.iterrows():
            print(f"{p['PassengerName']} - Риск: {p['RiskScore']} - Флаги: {p['RiskFlags']}")

        return final_report


# Запуск обработки
if __name__ == "__main__":
    processor = PassengerDataProcessor()
    final_data = processor.process_all()

    # Сохранение результатов
    final_data.to_csv('master_passenger_database.csv', index=False)
    print(f"\nРезультаты сохранены в master_passenger_database.csv")

    # Дополнительная статистика
    print(f"\n=== ДОПОЛНИТЕЛЬНАЯ СТАТИСТИКА ===")
    print(f"Пассажиры без даты рождения: {final_data['BirthDate'].isna().sum()}")
    print(f"Пассажиры без документов: {final_data['Documents'].isna().sum()}")
    print(
        f"Пассажиры с множеством документов: {len([d for d in final_data['Documents'] if d and len(d.split(';')) > 1])}")
    print(
        f"Самый частый пассажир: {final_data.loc[final_data['FlightCount'].idxmax(), 'PassengerName']} - {final_data['FlightCount'].max()} полетов")