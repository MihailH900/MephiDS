import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import json


class CompletePassengerAnalyzer:
    def __init__(self, master_file='master_passenger_database.csv',
                 skyteam_exchange_file='data/SkyTeam_Exchange.csv',
                 skyteam_timetable_file='data/SkyTeam_Timetable.csv',
                 boarding_data_file='data/BoardingDataRes_modified.csv',
                 boarding_pass_file='data/BoardingPassRes_modified.csv',
                 flight_xml_file='data/flight_from_xml_modified.csv',
                 sirena_file='data/Sirena-export-fixed_modified.csv',
                 output_dir='data/analysis_results'):

        self.master_file = master_file
        self.skyteam_exchange_file = skyteam_exchange_file
        self.skyteam_timetable_file = skyteam_timetable_file
        self.boarding_data_file = boarding_data_file
        self.boarding_pass_file = boarding_pass_file
        self.flight_xml_file = flight_xml_file
        self.sirena_file = sirena_file
        self.output_dir = output_dir

        self.df = None
        self.skyteam_data = None
        self.timetable_data = None
        self.boarding_data = None
        self.boarding_pass = None
        self.flight_xml = None
        self.sirena = None

        self.analysis_results = {}

        self.conflict_countries_2017 = {
            'SYR', 'YEM', 'IRQ', 'AFG', 'UKR', 'LBY', 'SOM', 'SSD', 'COG', 'CAF'
        }

        os.makedirs(self.output_dir, exist_ok=True)

    def load_all_data(self):
        print("Загрузка всех данных...")

        files_to_load = [
            (self.master_file, 'master_passenger_database'),
            (self.skyteam_exchange_file, 'SkyTeam_Exchange'),
            (self.skyteam_timetable_file, 'SkyTeam_Timetable'),
            (self.boarding_data_file, 'BoardingData'),
            (self.boarding_pass_file, 'BoardingPass'),
            (self.flight_xml_file, 'Flight_XML'),
            (self.sirena_file, 'Sirena')
        ]

        for file_path, file_name in files_to_load:
            try:
                if file_name == 'master_passenger_database':
                    self.df = pd.read_csv(file_path)
                    print(f"✓ {file_name}: {len(self.df)} записей")
                elif file_name == 'SkyTeam_Exchange':
                    self.skyteam_data = pd.read_csv(file_path)
                    print(f"✓ {file_name}: {len(self.skyteam_data)} записей")
                elif file_name == 'SkyTeam_Timetable':
                    self.timetable_data = pd.read_csv(file_path)
                    print(f"✓ {file_name}: {len(self.timetable_data)} записей")
                elif file_name == 'BoardingData':
                    self.boarding_data = pd.read_csv(file_path)
                    print(f"✓ {file_name}: {len(self.boarding_data)} записей")
                elif file_name == 'BoardingPass':
                    self.boarding_pass = pd.read_csv(file_path)
                    print(f"✓ {file_name}: {len(self.boarding_pass)} записей")
                elif file_name == 'Flight_XML':
                    self.flight_xml = pd.read_csv(file_path)
                    print(f"✓ {file_name}: {len(self.flight_xml)} записей")
                elif file_name == 'Sirena':
                    self.sirena = pd.read_csv(file_path)
                    print(f"✓ {file_name}: {len(self.sirena)} записей")
            except FileNotFoundError:
                print(f"⚠ {file_name}: файл не найден")
            except Exception as e:
                print(f"⚠ {file_name}: ошибка загрузки - {e}")

        return True

    def save_analysis_results(self, filename, data, format_type='csv'):
        try:
            filepath = os.path.join(self.output_dir, filename)

            if format_type == 'csv':
                if isinstance(data, pd.DataFrame):
                    data.to_csv(filepath, index=False, encoding='utf-8')
                else:
                    pd.DataFrame([data]).to_csv(filepath, index=False, encoding='utf-8')
            elif format_type == 'json':
                def make_serializable(obj):
                    if isinstance(obj, (np.integer, np.int64, np.int32)):
                        return int(obj)
                    elif isinstance(obj, (np.floating, np.float64, np.float32)):
                        return float(obj)
                    elif isinstance(obj, np.bool_):
                        return bool(obj)
                    elif isinstance(obj, np.ndarray):
                        return obj.tolist()
                    elif isinstance(obj, pd.DataFrame):
                        return obj.to_dict('records')
                    elif isinstance(obj, pd.Series):
                        return obj.astype(object).where(pd.notna(obj), None).to_dict()
                    elif isinstance(obj, dict):
                        return {k: make_serializable(v) for k, v in obj.items()}
                    elif isinstance(obj, list):
                        return [make_serializable(item) for item in obj]
                    elif pd.isna(obj):
                        return None
                    else:
                        return obj

                serializable_data = make_serializable(data)

                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(serializable_data, f, ensure_ascii=False, indent=2)

            print(f"✓ Результаты сохранены: {filepath}")
            return True
        except Exception as e:
            print(f"⚠ Ошибка сохранения {filename}: {e}")
            return False

    def validate_data_quality(self):
        print("\n=== ПРОВЕРКА КАЧЕСТВА ДАННЫХ ===")

        quality_report = {}

        if self.df is not None:
            quality_report['master_database'] = {
                'total_records': int(len(self.df)),
                'duplicates': int(self.df.duplicated().sum()),
                'null_values': {}
            }

            for col in self.df.columns:
                null_count = self.df[col].isna().sum()
                if null_count > 0:
                    percentage = float((null_count / len(self.df)) * 100)
                    quality_report['master_database']['null_values'][col] = {
                        'count': int(null_count),
                        'percentage': percentage
                    }

        self.analysis_results['data_quality'] = quality_report
        return quality_report

    def calculate_basic_statistics(self):
        print("\n=== БАЗОВАЯ СТАТИСТИКА ===")

        stats = {
            'total_passengers': int(len(self.df)),
            'passengers_with_birthdate': int(self.df['BirthDate'].notna().sum()),
            'passengers_without_birthdate': int(self.df['BirthDate'].isna().sum()),
            'passengers_with_documents': int(self.df['Documents'].notna().sum()),
            'passengers_without_documents': int(self.df['Documents'].isna().sum()),
            'male_passengers': int(self.df[self.df['Sex'] == 'Male'].shape[0]),
            'female_passengers': int(self.df[self.df['Sex'] == 'Female'].shape[0]),
            'unknown_gender': int(self.df[self.df['Sex'].isna()].shape[0])
        }

        print(f"Всего пассажиров: {stats['total_passengers']:,}")
        print(
            f"С датой рождения: {stats['passengers_with_birthdate']:,} ({stats['passengers_with_birthdate'] / stats['total_passengers'] * 100:.1f}%)")
        print(
            f"Без даты рождения: {stats['passengers_without_birthdate']:,} ({stats['passengers_without_birthdate'] / stats['total_passengers'] * 100:.1f}%)")
        print(
            f"С документами: {stats['passengers_with_documents']:,} ({stats['passengers_with_documents'] / stats['total_passengers'] * 100:.1f}%)")
        print(
            f"Без документов: {stats['passengers_without_documents']:,} ({stats['passengers_without_documents'] / stats['total_passengers'] * 100:.1f}%)")
        print(
            f"Мужчины: {stats['male_passengers']:,} ({stats['male_passengers'] / stats['total_passengers'] * 100:.1f}%)")
        print(
            f"Женщины: {stats['female_passengers']:,} ({stats['female_passengers'] / stats['total_passengers'] * 100:.1f}%)")
        print(
            f"Пол не указан: {stats['unknown_gender']:,} ({stats['unknown_gender'] / stats['total_passengers'] * 100:.1f}%)")

        self.analysis_results['basic_stats'] = stats
        self.save_analysis_results('basic_statistics.json', stats, 'json')
        return stats

    def calculate_bonus_program_statistics(self):
        print("\n=== СТАТИСТИКА ПРОГРАММ ЛОЯЛЬНОСТИ ===")

        with_bonus = self.df[self.df['BonusPrograms'].notna()].copy()
        with_bonus['BonusProgramCount'] = with_bonus['BonusPrograms'].apply(
            lambda x: len(str(x).split(';')) if pd.notna(x) else 0
        )

        bonus_stats = {
            'passengers_with_bonus': int(len(with_bonus)),
            'passengers_without_bonus': int(len(self.df) - len(with_bonus)),
            'multiple_bonus_passengers': int(len(with_bonus[with_bonus['BonusProgramCount'] > 1])),
            'single_bonus_passengers': int(len(with_bonus[with_bonus['BonusProgramCount'] == 1])),
            'max_bonus_programs': int(with_bonus['BonusProgramCount'].max() if len(with_bonus) > 0 else 0),
            'avg_bonus_programs': float(with_bonus['BonusProgramCount'].mean() if len(with_bonus) > 0 else 0),
            'median_bonus_programs': float(with_bonus['BonusProgramCount'].median() if len(with_bonus) > 0 else 0)
        }

        print(f"Пассажиров с программами лояльности: {bonus_stats['passengers_with_bonus']:,}")
        print(f"Пассажиров без программ лояльности: {bonus_stats['passengers_without_bonus']:,}")
        print(f"С несколькими программами: {bonus_stats['multiple_bonus_passengers']:,}")
        print(f"С одной программой: {bonus_stats['single_bonus_passengers']:,}")
        print(f"Максимум программ у одного пассажира: {bonus_stats['max_bonus_programs']}")
        print(f"Среднее количество программ: {bonus_stats['avg_bonus_programs']:.2f}")
        print(f"Медианное количество программ: {bonus_stats['median_bonus_programs']:.1f}")

        if len(with_bonus) > 0:
            program_distribution = with_bonus['BonusProgramCount'].value_counts().sort_index()
            print("\nРаспределение по количеству программ:")
            for count, passengers in program_distribution.items():
                print(f"  {count} программа(ы): {passengers:,} пассажиров")

            distribution_df = program_distribution.reset_index()
            distribution_df.columns = ['program_count', 'passenger_count']
            self.save_analysis_results('bonus_program_distribution.csv', distribution_df)

        self.analysis_results['bonus_stats'] = bonus_stats
        self.save_analysis_results('bonus_program_statistics.json', bonus_stats, 'json')
        return bonus_stats

    def calculate_risk_statistics(self):
        print("\n=== СТАТИСТИКА РИСКОВ ===")

        risk_stats = {
            'risk_score_range': [int(self.df['RiskScore'].min()), int(self.df['RiskScore'].max())],
            'avg_risk_score': float(self.df['RiskScore'].mean()),
            'median_risk_score': float(self.df['RiskScore'].median()),
            'high_risk_passengers': int(len(self.df[self.df['RiskScore'] > 50])),
            'medium_risk_passengers': int(len(self.df[(self.df['RiskScore'] > 10) & (self.df['RiskScore'] <= 50)])),
            'low_risk_passengers': int(len(self.df[self.df['RiskScore'] <= 10])),
            'zero_risk_passengers': int(len(self.df[self.df['RiskScore'] == 0]))
        }

        print(f"Диапазон оценок риска: {risk_stats['risk_score_range'][0]} - {risk_stats['risk_score_range'][1]}")
        print(f"Средняя оценка риска: {risk_stats['avg_risk_score']:.2f}")
        print(f"Медианная оценка риска: {risk_stats['median_risk_score']:.1f}")
        print(f"Высокий риск (>50): {risk_stats['high_risk_passengers']:,}")
        print(f"Средний риск (11-50): {risk_stats['medium_risk_passengers']:,}")
        print(f"Низкий риск (0-10): {risk_stats['low_risk_passengers']:,}")
        print(f"Нулевой риск: {risk_stats['zero_risk_passengers']:,}")

        risk_distribution = self.df['RiskScore'].value_counts().sort_index()
        print(f"Уникальных уровней риска: {len(risk_distribution)}")

        risk_distribution_df = risk_distribution.reset_index()
        risk_distribution_df.columns = ['risk_score', 'passenger_count']
        self.save_analysis_results('risk_score_distribution.csv', risk_distribution_df)

        self.analysis_results['risk_stats'] = risk_stats
        self.save_analysis_results('risk_statistics.json', risk_stats, 'json')
        return risk_stats

    def calculate_flight_statistics(self):
        print("\n=== СТАТИСТИКА ПЕРЕЛЕТОВ ===")

        flight_stats = {
            'total_flights': int(self.df['FlightCount'].sum()),
            'avg_flights_per_passenger': float(self.df['FlightCount'].mean()),
            'median_flights_per_passenger': float(self.df['FlightCount'].median()),
            'max_flights': int(self.df['FlightCount'].max()),
            'min_flights': int(self.df['FlightCount'].min()),
            'passengers_with_multiple_flights': int(len(self.df[self.df['FlightCount'] > 1])),
            'passengers_with_single_flight': int(len(self.df[self.df['FlightCount'] == 1])),
            'passengers_with_no_flights': int(len(self.df[self.df['FlightCount'] == 0]))
        }

        print(f"Всего перелетов в базе: {flight_stats['total_flights']:,}")
        print(f"Среднее количество перелетов на пассажира: {flight_stats['avg_flights_per_passenger']:.2f}")
        print(f"Медианное количество перелетов: {flight_stats['median_flights_per_passenger']:.1f}")
        print(f"Максимум перелетов у одного пассажира: {flight_stats['max_flights']}")
        print(f"Пассажиров с несколькими перелетами: {flight_stats['passengers_with_multiple_flights']:,}")
        print(f"Пассажиров с одним перелетом: {flight_stats['passengers_with_single_flight']:,}")
        print(f"Пассажиров без перелетов: {flight_stats['passengers_with_no_flights']:,}")

        self.analysis_results['flight_stats'] = flight_stats
        self.save_analysis_results('flight_statistics.json', flight_stats, 'json')
        return flight_stats

    def find_top_risky_passengers(self, top_n=15):
        print(f"\n=== ТОП-{top_n} САМЫХ ПОДОЗРИТЕЛЬНЫХ ПАССАЖИРОВ ===")

        top_risky = self.df.nlargest(top_n, 'RiskScore')[
            ['PassengerName', 'RiskScore', 'RiskFlags', 'FlightCount']
        ]

        for i, (_, passenger) in enumerate(top_risky.iterrows(), 1):
            print(f"{i:2d}. {passenger['PassengerName']:30} - Риск: {passenger['RiskScore']:3d} - "
                  f"Перелетов: {passenger['FlightCount']:3d} - Флаги: {passenger['RiskFlags']}")

        self.analysis_results['top_risky'] = top_risky.to_dict('records')
        self.save_analysis_results('top_risky_passengers.csv', top_risky)
        return top_risky

    def analyze_baggage_patterns_detailed(self):
        print("\n=== ДЕТАЛЬНЫЙ АНАЛИЗ БАГАЖА ===")

        baggage_results = {}

        if self.boarding_data is not None:
            baggage_analysis = self.boarding_data['Baggage'].value_counts()
            print("Распределение типов багажа из BoardingData:")
            for baggage_type, count in baggage_analysis.items():
                print(f"  {baggage_type}: {count} пассажиров")

            baggage_df = baggage_analysis.reset_index()
            baggage_df.columns = ['baggage_type', 'passenger_count']
            self.save_analysis_results('boarding_baggage_analysis.csv', baggage_df)

            baggage_results['boarding_data'] = baggage_analysis.to_dict()

        if self.sirena is not None:
            sirena_baggage = self.sirena['Baggage'].value_counts()
            print("\nТоп-15 самых частых типов багажа из Sirena:")
            top_baggage = sirena_baggage.head(15)
            for baggage_type, count in top_baggage.items():
                print(f"  {baggage_type}: {count} пассажиров")

            top_baggage_df = top_baggage.reset_index()
            top_baggage_df.columns = ['baggage_type', 'passenger_count']
            self.save_analysis_results('sirena_top_baggage.csv', top_baggage_df)

            baggage_results['sirena_top_baggage'] = top_baggage.to_dict()
            baggage_results['sirena_total_types'] = int(len(sirena_baggage))

        self.analysis_results['baggage_analysis'] = baggage_results
        self.save_analysis_results('baggage_analysis.json', baggage_results, 'json')
        return baggage_results

    def analyze_seasonal_travel_patterns(self):
        print("\n=== СЕЗОННЫЕ ПАТТЕРНЫ ПУТЕШЕСТВИЙ ===")

        seasonal_results = {}

        try:
            if self.skyteam_data is not None:
                date_column = 'data'

                if date_column not in self.skyteam_data.columns:
                    print("⚠ В данных SkyTeam не найдена колонка 'data' с датами")
                    return seasonal_results

                source_data = self.skyteam_data.copy()
                print(f"✓ Обнаружено {len(source_data)} записей в данных SkyTeam")

                source_data[date_column] = pd.to_datetime(source_data[date_column], errors='coerce')
                source_data = source_data.dropna(subset=[date_column])

                print(f"✓ После обработки дат: {len(source_data)} валидных записей")

                source_data['Month'] = source_data[date_column].dt.month
                source_data['Year'] = source_data[date_column].dt.year
                source_data['Day'] = source_data[date_column].dt.day
                source_data['DayOfWeek'] = source_data[date_column].dt.dayofweek
                source_data['Week'] = source_data[date_column].dt.isocalendar().week

                monthly_stats = source_data['Month'].value_counts().sort_index()

                months = ['Янв', 'Фев', 'Мар', 'Апр', 'Май', 'Июн',
                          'Июл', 'Авг', 'Сен', 'Окт', 'Ноя', 'Дек']

                print("\n📊 ПЕРЕЛЕТЫ ПО МЕСЯЦАМ:")
                total_flights = monthly_stats.sum()
                monthly_data = {}

                for month_num in range(1, 13):
                    count = monthly_stats.get(month_num, 0)
                    percentage = (count / total_flights) * 100 if total_flights > 0 else 0
                    print(f"  {months[month_num - 1]}: {count} рейсов ({percentage:.1f}%)")
                    monthly_data[months[month_num - 1]] = {
                        'flights': int(count),
                        'percentage': float(percentage)
                    }

                yearly_stats = source_data['Year'].value_counts().sort_index()
                print("\n📊 ПЕРЕЛЕТЫ ПО ГОДАМ:")
                yearly_data = {}
                for year, count in yearly_stats.items():
                    percentage = (count / total_flights) * 100
                    print(f"  {int(year)}: {count} рейсов ({percentage:.1f}%)")
                    yearly_data[int(year)] = {
                        'flights': int(count),
                        'percentage': float(percentage)
                    }

                season_mapping = {
                    12: 'Зима', 1: 'Зима', 2: 'Зима',
                    3: 'Весна', 4: 'Весна', 5: 'Весна',
                    6: 'Лето', 7: 'Лето', 8: 'Лето',
                    9: 'Осень', 10: 'Осень', 11: 'Осень'
                }

                source_data['Season'] = source_data['Month'].map(season_mapping)
                seasonal_stats = source_data['Season'].value_counts()

                print("\n📊 ПЕРЕЛЕТЫ ПО СЕЗОНАМ:")
                seasonal_data = {}
                for season, count in seasonal_stats.items():
                    percentage = (count / total_flights) * 100
                    print(f"  {season}: {count} рейсов ({percentage:.1f}%)")
                    seasonal_data[season] = {
                        'flights': int(count),
                        'percentage': float(percentage)
                    }

                source_data['Quarter'] = source_data['Month'].apply(lambda x: (x - 1) // 3 + 1)
                quarterly_stats = source_data['Quarter'].value_counts().sort_index()

                print("\n📊 ПЕРЕЛЕТЫ ПО КВАРТАЛАМ:")
                quarterly_data = {}
                quarter_names = {1: 'Q1 (Янв-Мар)', 2: 'Q2 (Апр-Июн)', 3: 'Q3 (Июл-Сен)', 4: 'Q4 (Окт-Дек)'}

                for quarter, count in quarterly_stats.items():
                    percentage = (count / total_flights) * 100
                    print(f"  {quarter_names[quarter]}: {count} рейсов ({percentage:.1f}%)")
                    quarterly_data[quarter_names[quarter]] = {
                        'flights': int(count),
                        'percentage': float(percentage)
                    }

                day_names = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
                daily_stats = source_data['DayOfWeek'].value_counts().sort_index()

                print("\n📊 ПЕРЕЛЕТЫ ПО ДНЯМ НЕДЕЛИ:")
                daily_data = {}
                for day_num in range(7):
                    count = daily_stats.get(day_num, 0)
                    percentage = (count / total_flights) * 100
                    print(f"  {day_names[day_num]}: {count} рейсов ({percentage:.1f}%)")
                    daily_data[day_names[day_num]] = {
                        'flights': int(count),
                        'percentage': float(percentage)
                    }

                peak_month_num = monthly_stats.idxmax()
                peak_month_name = months[peak_month_num - 1]
                peak_count = monthly_stats.max()

                low_month_num = monthly_stats.idxmin()
                low_month_name = months[low_month_num - 1]
                low_count = monthly_stats.min()

                peak_day_num = daily_stats.idxmax()
                peak_day_name = day_names[peak_day_num]
                peak_day_count = daily_stats.max()

                print(f"\n🎯 КЛЮЧЕВЫЕ НАХОДКИ:")
                print(
                    f"  Пиковый месяц: {peak_month_name} ({peak_count} рейсов, {(peak_count / total_flights) * 100:.1f}%)")
                print(
                    f"  Минимальный месяц: {low_month_name} ({low_count} рейсов, {(low_count / total_flights) * 100:.1f}%)")
                print(f"  Самый загруженный день: {peak_day_name} ({peak_day_count} рейсов)")
                print(f"  Общее количество рейсов: {total_flights}")
                print(
                    f"  Период данных: {source_data[date_column].min().strftime('%Y-%m-%d')} - {source_data[date_column].max().strftime('%Y-%m-%d')}")

                monthly_df = pd.DataFrame([
                    {'month': month, 'flights': data['flights'], 'percentage': data['percentage']}
                    for month, data in monthly_data.items()
                ])
                self.save_analysis_results('monthly_flights.csv', monthly_df)

                seasonal_df = pd.DataFrame([
                    {'season': season, 'flights': data['flights'], 'percentage': data['percentage']}
                    for season, data in seasonal_data.items()
                ])
                self.save_analysis_results('seasonal_flights.csv', seasonal_df)

                daily_df = pd.DataFrame([
                    {'day': day, 'flights': data['flights'], 'percentage': data['percentage']}
                    for day, data in daily_data.items()
                ])
                self.save_analysis_results('daily_flights.csv', daily_df)

                detailed_monthly = source_data.groupby(['Year', 'Month']).size().reset_index(name='flights')
                detailed_monthly['MonthName'] = detailed_monthly['Month'].apply(lambda x: months[x - 1])
                self.save_analysis_results('detailed_monthly_flights.csv', detailed_monthly)

                monthly_trend = source_data.groupby([source_data[date_column].dt.to_period('M')]).size()
                monthly_trend_df = monthly_trend.reset_index()
                monthly_trend_df.columns = ['month', 'flights']
                monthly_trend_df['month'] = monthly_trend_df['month'].astype(str)
                self.save_analysis_results('monthly_trend.csv', monthly_trend_df)

                seasonal_results = {
                    'monthly': monthly_data,
                    'seasonal': seasonal_data,
                    'yearly': yearly_data,
                    'quarterly': quarterly_data,
                    'daily': daily_data,
                    'total_flights': int(total_flights),
                    'date_range': {
                        'start': source_data[date_column].min().strftime('%Y-%m-%d'),
                        'end': source_data[date_column].max().strftime('%Y-%m-%d')
                    },
                    'peak_periods': {
                        'month': {
                            'name': peak_month_name,
                            'flights': int(peak_count),
                            'percentage': float((peak_count / total_flights) * 100)
                        },
                        'low_month': {
                            'name': low_month_name,
                            'flights': int(low_count),
                            'percentage': float((low_count / total_flights) * 100)
                        },
                        'peak_day': {
                            'name': peak_day_name,
                            'flights': int(peak_day_count),
                            'percentage': float((peak_day_count / total_flights) * 100)
                        }
                    },
                    'data_summary': {
                        'total_records': int(len(source_data)),
                        'years_covered': int(len(yearly_stats)),
                        'months_covered': int(len(monthly_stats)),
                        'date_column': date_column
                    }
                }

            else:
                print("⚠ Данные SkyTeam не загружены для анализа сезонности")

        except Exception as e:
            print(f"⚠ Ошибка анализа сезонных паттернов: {e}")
            import traceback
            print(f"Детали ошибки: {traceback.format_exc()}")

        self.analysis_results['seasonal_patterns'] = seasonal_results
        self.save_analysis_results('seasonal_analysis.json', seasonal_results, 'json')
        return seasonal_results

    def analyze_bonus_program_anomalies(self):
        print("\n=== 1. АНОМАЛИИ ПРОГРАММ ЛОЯЛЬНОСТИ ===")

        try:
            with_bonus = self.df[self.df['BonusPrograms'].notna()].copy()
            with_bonus['BonusProgramCount'] = with_bonus['BonusPrograms'].apply(
                lambda x: len(str(x).split(';')) if pd.notna(x) else 0
            )

            high_bonus_low_flights = with_bonus[
                (with_bonus['BonusProgramCount'] >= 2) &
                (with_bonus['FlightCount'] <= 3)
                ]

            print(f"Пассажиры с высокими программами но малым количеством перелетов: {len(high_bonus_low_flights)}")

            results = {
                'suspicious_passengers_count': int(len(high_bonus_low_flights))
            }

            if len(high_bonus_low_flights) > 0:
                print("Топ подозрительных:")
                top_suspicious = high_bonus_low_flights.nlargest(10, 'BonusProgramCount')

                suspicious_list = []
                for _, p in top_suspicious.iterrows():
                    print(f"  {p['PassengerName']}: {p['BonusProgramCount']} программ, {p['FlightCount']} перелетов")
                    suspicious_list.append({
                        'name': str(p['PassengerName']),
                        'bonus_programs': int(p['BonusProgramCount']),
                        'flights': int(p['FlightCount']),
                        'risk_score': int(p['RiskScore'])
                    })

                results['top_suspicious'] = suspicious_list
                self.save_analysis_results('bonus_anomaly_passengers.csv', top_suspicious)

            self.analysis_results['high_bonus_low_flights'] = results
            self.save_analysis_results('bonus_anomalies_analysis.json', results, 'json')
            return results

        except Exception as e:
            print(f"⚠ Ошибка анализа аномалий программ лояльности: {e}")
            return {}

    def analyze_bonus_program_sharing(self):
        print("\n=== 2. СОВМЕСТНОЕ ИСПОЛЬЗОВАНИЕ ПРОГРАММ ===")

        try:
            program_to_passengers = {}

            for _, passenger in self.df.iterrows():
                if pd.notna(passenger['BonusPrograms']):
                    programs = str(passenger['BonusPrograms']).split(';')
                    for program in programs:
                        if program.strip():
                            clean_program = program.strip()
                            if clean_program not in program_to_passengers:
                                program_to_passengers[clean_program] = []
                            program_to_passengers[clean_program].append(str(passenger['PassengerName']))

            shared_programs = {prog: passengers for prog, passengers in program_to_passengers.items()
                               if len(passengers) > 1}

            print(f"Программ лояльности, используемых несколькими людьми: {len(shared_programs)}")

            results = {
                'shared_programs_count': int(len(shared_programs)),
                'multi_user_programs': int(len([p for p, users in shared_programs.items() if len(users) > 2]))
            }

            if shared_programs:
                print("Самые популярные программы (по количеству пользователей):")
                sorted_shared = sorted(shared_programs.items(), key=lambda x: len(x[1]), reverse=True)[:10]

                top_programs = []
                for program, passengers in sorted_shared:
                    print(f"  {program}: {len(passengers)} человек")
                    top_programs.append({
                        'program': str(program),
                        'user_count': int(len(passengers))
                    })

                results['top_shared_programs'] = top_programs

                shared_df = pd.DataFrame([
                    {'program': prog, 'user_count': len(users)}
                    for prog, users in sorted_shared
                ])
                self.save_analysis_results('shared_bonus_programs.csv', shared_df)

            self.analysis_results['shared_programs'] = results
            self.save_analysis_results('bonus_sharing_analysis.json', results, 'json')
            return results

        except Exception as e:
            print(f"⚠ Ошибка анализа совместного использования программ: {e}")
            return {}

    def analyze_frequent_flights_short_period(self):
        print("\n=== 3. ЧАСТЫЕ ПЕРЕЛЕТЫ ЗА КОРОТКИЙ ПЕРИОД ===")

        try:
            suspicious_passengers = []

            for _, passenger in self.df.iterrows():
                if passenger['FlightCount'] > 5 and pd.notna(passenger['FirstFlight']) and pd.notna(
                        passenger['LastFlight']):
                    try:
                        first_date = datetime.strptime(passenger['FirstFlight'], '%Y-%m-%d')
                        last_date = datetime.strptime(passenger['LastFlight'], '%Y-%m-%d')
                        days_diff = (last_date - first_date).days

                        if days_diff > 0:
                            flights_per_day = passenger['FlightCount'] / days_diff

                            if flights_per_day > 0.3:
                                suspicious_passengers.append({
                                    'PassengerName': passenger['PassengerName'],
                                    'FlightCount': passenger['FlightCount'],
                                    'PeriodDays': days_diff,
                                    'FlightsPerDay': round(flights_per_day, 2),
                                    'RiskScore': passenger['RiskScore'],
                                    'FirstFlight': passenger['FirstFlight'],
                                    'LastFlight': passenger['LastFlight']
                                })
                    except:
                        continue

            suspicious_df = pd.DataFrame(suspicious_passengers)

            print(f"Пассажиров с аномально частыми перелетами: {len(suspicious_df)}")

            results = {
                'suspicious_passengers_count': int(len(suspicious_df))
            }

            if len(suspicious_df) > 0:
                print("Топ по частоте перелетов:")
                top_frequent = suspicious_df.nlargest(10, 'FlightsPerDay')

                frequent_list = []
                for _, p in top_frequent.iterrows():
                    print(
                        f"  {p['PassengerName']}: {p['FlightsPerDay']} перел./день ({p['FlightCount']} за {p['PeriodDays']} дн.)")
                    frequent_list.append({
                        'name': str(p['PassengerName']),
                        'flights_per_day': float(p['FlightsPerDay']),
                        'total_flights': int(p['FlightCount']),
                        'period_days': int(p['PeriodDays']),
                        'risk_score': int(p['RiskScore'])
                    })

                results['top_frequent'] = frequent_list
                self.save_analysis_results('frequent_flyers_anomalies.csv', top_frequent)

            self.analysis_results['frequent_flyers_short_period'] = results
            self.save_analysis_results('frequent_flights_analysis.json', results, 'json')
            return results

        except Exception as e:
            print(f"⚠ Ошибка анализа частых перелетов: {e}")
            return {}

    def analyze_conflict_zone_travel(self):
        print("\n=== 7. ПЕРЕЛЕТЫ В ЗОНЫ КОНФЛИКТОВ ===")

        try:
            if self.skyteam_data is not None:
                conflict_flights = self.skyteam_data[
                    self.skyteam_data['To'].isin(self.conflict_countries_2017) |
                    self.skyteam_data['From'].isin(self.conflict_countries_2017)
                    ]

                print(f"Перелетов связанных с зонами конфликтов: {len(conflict_flights)}")

                results = {
                    'conflict_zone_flights_count': int(len(conflict_flights))
                }

                if len(conflict_flights) > 0:
                    print("Направления в зоны конфликтов:")
                    conflict_routes = conflict_flights.groupby(['From', 'To']).size().sort_values(ascending=False)

                    routes_list = []
                    for (from_loc, to_loc), count in conflict_routes.head(10).items():
                        print(f"  {from_loc} -> {to_loc}: {count} рейсов")
                        routes_list.append({
                            'from': str(from_loc),
                            'to': str(to_loc),
                            'flight_count': int(count)
                        })

                    results['top_conflict_routes'] = routes_list

                    routes_df = pd.DataFrame(routes_list)
                    self.save_analysis_results('conflict_zone_routes.csv', routes_df)

                self.analysis_results['conflict_zone_travel'] = results
                self.save_analysis_results('conflict_zone_analysis.json', results, 'json')
                return results

        except Exception as e:
            print(f"⚠ Ошибка анализа перелетов в зоны конфликтов: {e}")

        return {}

    def analyze_frequent_international_routes(self):

        print("\n=== 8. ЧАСТЫЕ МЕЖДУНАРОДНЫЕ МАРШРУТЫ ===")

        try:
            if self.skyteam_data is not None:
                popular_routes = self.skyteam_data.groupby(['From', 'To']).size().sort_values(ascending=False)

                international_routes = []
                for (from_city, to_city), count in popular_routes.items():
                    if from_city != to_city and len(from_city) == 3 and len(to_city) == 3:
                        international_routes.append({
                            'from': str(from_city),
                            'to': str(to_city),
                            'flight_count': int(count)
                        })

                international_count = len(international_routes)

                print(f"Всего международных маршрутов: {international_count}")
                print("Топ-15 самых частых международных маршрутов:")

                top_routes = sorted(international_routes, key=lambda x: x['flight_count'], reverse=True)[:15]

                for i, route in enumerate(top_routes, 1):
                    print(f"  {i:2d}. {route['from']} -> {route['to']}: {route['flight_count']} рейсов")

                results = {
                    'total_international_routes': int(international_count),
                    'top_routes': top_routes
                }

                routes_df = pd.DataFrame(top_routes)
                self.save_analysis_results('top_international_routes.csv', routes_df)

                all_routes_df = pd.DataFrame(international_routes)
                self.save_analysis_results('all_international_routes.csv', all_routes_df)

                self.analysis_results['frequent_international_routes'] = results
                self.save_analysis_results('international_routes_analysis.json', results, 'json')
                return results

        except Exception as e:
            print(f"⚠ Ошибка анализа международных маршрутов: {e}")

        return {}

    def generate_comprehensive_report(self):
        print("\n" + "=" * 70)
        print("ПОЛНЫЙ КОМПЛЕКСНЫЙ ОТЧЕТ ПО АНАЛИЗУ ПАССАЖИРОВ")
        print("=" * 70)

        basic = self.analysis_results.get('basic_stats', {})
        risk = self.analysis_results.get('risk_stats', {})
        flight = self.analysis_results.get('flight_stats', {})
        bonus = self.analysis_results.get('bonus_stats', {})

        report = {
            'summary': {
                'total_passengers': basic.get('total_passengers', 0),
                'avg_risk_score': risk.get('avg_risk_score', 0),
                'total_flights': flight.get('total_flights', 0),
                'passengers_with_bonus': bonus.get('passengers_with_bonus', 0)
            },
            'key_findings': [],
            'recommendations': []
        }

        print(f"\nОСНОВНЫЕ МЕТРИКИ:")
        print(f"  • Всего пассажиров: {report['summary']['total_passengers']:,}")
        print(f"  • Средняя оценка риска: {report['summary']['avg_risk_score']:.2f}")
        print(f"  • Всего перелетов: {report['summary']['total_flights']:,}")
        print(f"  • Пассажиров с программами лояльности: {report['summary']['passengers_with_bonus']:,}")

        print(f"\nКЛЮЧЕВЫЕ НАХОДКИ:")

        high_bonus = self.analysis_results.get('high_bonus_low_flights', {})
        if high_bonus.get('suspicious_passengers_count', 0) > 0:
            finding = f"{high_bonus['suspicious_passengers_count']} пассажиров с аномалиями программ лояльности"
            print(f"  • {finding}")
            report['key_findings'].append(finding)

        shared = self.analysis_results.get('shared_programs', {})
        if shared.get('multi_user_programs', 0) > 0:
            finding = f"{shared['multi_user_programs']} программ используются >2 людьми"
            print(f"  • {finding}")
            report['key_findings'].append(finding)

        frequent = self.analysis_results.get('frequent_flyers_short_period', {})
        if frequent.get('suspicious_passengers_count', 0) > 0:
            finding = f"{frequent['suspicious_passengers_count']} пассажиров с аномальной частотой перелетов"
            print(f"  • {finding}")
            report['key_findings'].append(finding)

        high_risk = risk.get('high_risk_passengers', 0)
        if high_risk > 0:
            finding = f"{high_risk} пассажиров с высоким уровнем риска"
            print(f"  • {finding}")
            report['key_findings'].append(finding)

        conflict = self.analysis_results.get('conflict_zone_travel', {})
        if conflict.get('conflict_zone_flights_count', 0) > 0:
            finding = f"{conflict['conflict_zone_flights_count']} перелетов в зоны конфликтов"
            print(f"  • {finding}")
            report['key_findings'].append(finding)

        print(f"\nРЕКОМЕНДАЦИИ:")
        recommendations = []

        if high_bonus.get('suspicious_passengers_count', 0) > 5:
            recommendations.append("Детально проверить пассажиров с аномалиями программ лояльности")

        if shared.get('multi_user_programs', 0) > 10:
            recommendations.append("Исследовать программы лояльности с множественным использованием")

        if frequent.get('suspicious_passengers_count', 0) > 10:
            recommendations.append("Проанализировать пассажиров с экстремальной частотой перелетов")

        if high_risk > 50:
            recommendations.append("Приоритетная проверка пассажиров высокого риска")

        if conflict.get('conflict_zone_flights_count', 0) > 0:
            recommendations.append("Усилить контроль за перелетами в зоны конфликтов")

        if not recommendations:
            recommendations.append("Провести выборочную проверку случайных пассажиров для калибровки системы")

        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec}")
            report['recommendations'].append(rec)

        self.save_analysis_results('comprehensive_report.json', report, 'json')

        report_text = self._generate_text_report(report)
        with open(os.path.join(self.output_dir, 'comprehensive_report.txt'), 'w', encoding='utf-8') as f:
            f.write(report_text)

        self.analysis_results['comprehensive_report'] = report
        return report

    def _generate_text_report(self, report):
        text = "ПОЛНЫЙ КОМПЛЕКСНЫЙ ОТЧЕТ ПО АНАЛИЗУ ПАССАЖИРОВ\n"
        text += "=" * 70 + "\n\n"

        text += "ОСНОВНЫЕ МЕТРИКИ:\n"
        text += f"  • Всего пассажиров: {report['summary']['total_passengers']:,}\n"
        text += f"  • Средняя оценка риска: {report['summary']['avg_risk_score']:.2f}\n"
        text += f"  • Всего перелетов: {report['summary']['total_flights']:,}\n"
        text += f"  • Пассажиров с программами лояльности: {report['summary']['passengers_with_bonus']:,}\n\n"

        text += "КЛЮЧЕВЫЕ НАХОДКИ:\n"
        for finding in report['key_findings']:
            text += f"  • {finding}\n"

        text += "\nРЕКОМЕНДАЦИИ:\n"
        for i, rec in enumerate(report['recommendations'], 1):
            text += f"  {i}. {rec}\n"

        return text

    def run_complete_analysis(self):
        if not self.load_all_data():
            return None

        print("\n" + "=" * 70)
        print("ЗАПУСК ПОЛНОГО АНАЛИЗА ВСЕХ ДАННЫХ")
        print("=" * 70)

        analysis_steps = [
            ("Проверка качества данных", self.validate_data_quality),
            ("Базовая статистика", self.calculate_basic_statistics),
            ("Статистика программ лояльности", self.calculate_bonus_program_statistics),
            ("Статистика рисков", self.calculate_risk_statistics),
            ("Статистика перелетов", self.calculate_flight_statistics),
            ("Топ подозрительных пассажиров", lambda: self.find_top_risky_passengers(15)),
            ("Анализ багажа", self.analyze_baggage_patterns_detailed),
            ("Сезонные паттерны", self.analyze_seasonal_travel_patterns),
            ("Аномалии программ лояльности", self.analyze_bonus_program_anomalies),
            ("Совместное использование программ", self.analyze_bonus_program_sharing),
            ("Частые перелеты", self.analyze_frequent_flights_short_period),
            ("Перелеты в зоны конфликтов", self.analyze_conflict_zone_travel),
            ("Международные маршруты", self.analyze_frequent_international_routes),
            ("Сводный отчет", self.generate_comprehensive_report)
        ]

        for step_name, step_method in analysis_steps:
            print(f"\n--- ВЫПОЛНЯЕТСЯ: {step_name} ---")
            try:
                step_method()
            except Exception as e:
                print(f"⚠ Ошибка в {step_name}: {e}")

        self.save_analysis_results('all_analysis_results.json', self.analysis_results, 'json')

        return self.analysis_results


def run_complete_analysis():
    analyzer = CompletePassengerAnalyzer()
    return analyzer.run_complete_analysis()


if __name__ == "__main__":
    print("ПОЛНЫЙ АНАЛИЗ ДАННЫХ ПАССАЖИРОВ")
    print("Включая первоначальную статистику, дополнительные запросы и 9 гипотез")
    print("=" * 70)

    analyzer = CompletePassengerAnalyzer()
    results = analyzer.run_complete_analysis()

    if results:
        print("\n" + "=" * 70)
        print("АНАЛИЗ ЗАВЕРШЕН УСПЕШНО!")
        print("=" * 70)
        print(f"Результаты сохранены в папку: {analyzer.output_dir}")
        print("Доступные файлы:")
        for file in os.listdir(analyzer.output_dir):
            if file.endswith(('.csv', '.json', '.txt')):
                print(f"  - {file}")
    else:
        print("\nОшибка при выполнении анализа!")