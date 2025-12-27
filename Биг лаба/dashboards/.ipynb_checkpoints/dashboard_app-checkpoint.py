import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

try:
    import plotly.express as px
    import plotly.graph_objects as go
    import plotly.subplots as sp

    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    print("Plotly не установлен. Установите: pip install plotly")

try:
    import dash
    from dash import dcc, html, Input, Output, callback

    DASH_AVAILABLE = True
except ImportError:
    DASH_AVAILABLE = False
    print("Dash не установлен. Установите: pip install dash")


class PassengerAnalysisDashboard:
    def __init__(self, analysis_results_dir='data/analysis_results'):
        self.analysis_results_dir = analysis_results_dir
        self.analysis_data = {}

        # Загрузка данных
        self.load_analysis_data()

        if DASH_AVAILABLE:
            self.app = dash.Dash(__name__, title='Анализ пассажиров - Дашборд')
            self.app.layout = self.create_layout()
        else:
            print("Dash не доступен, создание веб-дашборда пропущено")

    def load_analysis_data(self):
        """Загрузка результатов анализа из сгенерированных файлов"""
        print("Загрузка данных для дашборда...")

        try:
            # Загрузка основного файла со всеми результатами
            with open(os.path.join(self.analysis_results_dir, 'all_analysis_results.json'), 'r', encoding='utf-8') as f:
                self.analysis_data = json.load(f)
            print("✓ all_analysis_results.json загружен")
        except FileNotFoundError:
            print("⚠ all_analysis_results.json не найден")

        # Загрузка CSV файлов
        self.data_files = {}
        csv_files = {
            'risk_distribution': 'risk_score_distribution.csv',
            'bonus_distribution': 'bonus_program_distribution.csv',
            'top_risky': 'top_risky_passengers.csv',
            'international_routes': 'top_international_routes.csv',
            'monthly_flights': 'monthly_flights.csv',
            'seasonal_flights': 'seasonal_flights.csv',
            'daily_flights': 'daily_flights.csv'
        }

        for key, filename in csv_files.items():
            try:
                self.data_files[key] = pd.read_csv(os.path.join(self.analysis_results_dir, filename))
                print(f"✓ {filename} загружен")
            except FileNotFoundError:
                print(f"⚠ {filename} не найден")
                self.data_files[key] = pd.DataFrame()

    def create_kpi_cards(self):
        """Создание карточек с KPI метриками"""
        basic_stats = self.analysis_data.get('basic_stats', {})
        risk_stats = self.analysis_data.get('risk_stats', {})
        flight_stats = self.analysis_data.get('flight_stats', {})
        bonus_stats = self.analysis_data.get('bonus_stats', {})

        cards = []

        metrics = [
            {
                'value': f"{basic_stats.get('total_passengers', 0):,}",
                'label': 'Всего пассажиров',
                'color': '#3498db'
            },
            {
                'value': f"{risk_stats.get('high_risk_passengers', 0):,}",
                'label': 'Пассажиров высокого риска',
                'color': '#e74c3c'
            },
            {
                'value': f"{flight_stats.get('total_flights', 0):,}",
                'label': 'Всего перелетов',
                'color': '#2ecc71'
            },
            {
                'value': f"{bonus_stats.get('passengers_with_bonus', 0):,}",
                'label': 'С программами лояльности',
                'color': '#f39c12'
            }
        ]

        for metric in metrics:
            card = html.Div([
                html.Div([
                    html.H3(metric['value'], style={'color': metric['color'], 'margin': '0', 'fontSize': '28px'}),
                    html.P(metric['label'], style={'color': '#7f8c8d', 'margin': '0', 'fontSize': '14px'})
                ], style={
                    'padding': '20px',
                    'backgroundColor': 'white',
                    'borderRadius': '8px',
                    'boxShadow': '0 2px 4px rgba(0,0,0,0.1)',
                    'textAlign': 'center'
                })
            ], className='three columns')
            cards.append(card)

        return html.Div(cards, className='row', style={'marginBottom': '30px'})

    def create_risk_distribution_chart(self):
        """График распределения оценок риска"""
        if 'risk_distribution' not in self.data_files or self.data_files['risk_distribution'].empty:
            return self.create_empty_chart("Нет данных о распределении рисков")

        df = self.data_files['risk_distribution']
        fig = px.bar(df, x='risk_score', y='passenger_count',
                     title="Распределение пассажиров по оценкам риска",
                     labels={'risk_score': 'Оценка риска', 'passenger_count': 'Количество пассажиров'})
        fig.update_traces(marker_color='#e74c3c')
        fig.update_layout(plot_bgcolor='white')
        return fig

    def create_bonus_distribution_chart(self):
        """График распределения программ лояльности"""
        if 'bonus_distribution' not in self.data_files or self.data_files['bonus_distribution'].empty:
            return self.create_empty_chart("Нет данных о программах лояльности")

        df = self.data_files['bonus_distribution']
        fig = px.pie(df, values='passenger_count', names='program_count',
                     title="Распределение по количеству программ лояльности")
        fig.update_traces(textposition='inside', textinfo='percent+label')
        return fig

    def create_monthly_flights_chart(self):
        """График перелетов по месяцам"""
        if 'monthly_flights' not in self.data_files or self.data_files['monthly_flights'].empty:
            return self.create_empty_chart("Нет данных по месяцам")

        df = self.data_files['monthly_flights']
        fig = px.line(df, x='month', y='flights',
                      title="Перелеты по месяцам",
                      labels={'month': 'Месяц', 'flights': 'Количество рейсов'})
        fig.update_traces(line_color='#f39c12', marker_color='#e67e22', mode='lines+markers')
        return fig

    def create_seasonal_chart(self):
        """График перелетов по сезонам"""
        if 'seasonal_flights' not in self.data_files or self.data_files['seasonal_flights'].empty:
            return self.create_empty_chart("Нет данных по сезонам")

        df = self.data_files['seasonal_flights']
        fig = px.bar(df, x='season', y='flights',
                     title="Перелеты по сезонам",
                     labels={'season': 'Сезон', 'flights': 'Количество рейсов'})
        fig.update_traces(marker_color='#3498db')
        return fig

    def create_international_routes_chart(self):
        """График международных маршрутов"""
        if 'international_routes' not in self.data_files or self.data_files['international_routes'].empty:
            return self.create_empty_chart("Нет данных о маршрутах")

        df = self.data_files['international_routes'].head(15)
        df['route'] = df['from'] + ' → ' + df['to']

        fig = px.bar(df, y='route', x='flight_count', orientation='h',
                     title="Топ-15 международных маршрутов",
                     labels={'flight_count': 'Количество рейсов', 'route': 'Маршрут'})
        fig.update_traces(marker_color='#9b59b6')
        fig.update_layout(yaxis={'categoryorder': 'total ascending'})
        return fig

    def create_risk_categories_chart(self):
        """График категорий риска"""
        risk_stats = self.analysis_data.get('risk_stats', {})

        categories = {
            'Высокий риск': risk_stats.get('high_risk_passengers', 0),
            'Средний риск': risk_stats.get('medium_risk_passengers', 0),
            'Низкий риск': risk_stats.get('low_risk_passengers', 0),
            'Нулевой риск': risk_stats.get('zero_risk_passengers', 0)
        }

        fig = px.pie(values=list(categories.values()), names=list(categories.keys()),
                     title="Распределение по категориям риска",
                     color_discrete_sequence=['#e74c3c', '#f39c12', '#f1c40f', '#2ecc71'])
        return fig

    def create_daily_flights_chart(self):
        """График перелетов по дням недели"""
        if 'daily_flights' not in self.data_files or self.data_files['daily_flights'].empty:
            return self.create_empty_chart("Нет данных по дням недели")

        df = self.data_files['daily_flights']
        fig = px.bar(df, x='day', y='flights',
                     title="Перелеты по дням недели",
                     labels={'day': 'День недели', 'flights': 'Количество рейсов'})
        fig.update_traces(marker_color='#e67e22')
        return fig

    def create_empty_chart(self, message):
        """Создание пустого графика с сообщением"""
        fig = go.Figure()
        fig.add_annotation(text=message, xref="paper", yref="paper",
                           x=0.5, y=0.5, xanchor='center', yanchor='middle',
                           showarrow=False, font=dict(size=16))
        fig.update_layout(plot_bgcolor='white')
        return fig

    def create_stats_table(self):
        """Таблица основной статистики"""
        basic_stats = self.analysis_data.get('basic_stats', {})
        risk_stats = self.analysis_data.get('risk_stats', {})
        flight_stats = self.analysis_data.get('flight_stats', {})

        stats_data = [
            {'Метрика': 'Всего пассажиров', 'Значение': f"{basic_stats.get('total_passengers', 0):,}"},
            {'Метрика': 'Средняя оценка риска', 'Значение': f"{risk_stats.get('avg_risk_score', 0):.2f}"},
            {'Метрика': 'Всего перелетов', 'Значение': f"{flight_stats.get('total_flights', 0):,}"},
            {'Метрика': 'Пассажиров с документами', 'Значение': f"{basic_stats.get('passengers_with_documents', 0):,}"},
            {'Метрика': 'Высокий риск (>50)', 'Значение': f"{risk_stats.get('high_risk_passengers', 0):,}"},
            {'Метрика': 'Средний риск (11-50)', 'Значение': f"{risk_stats.get('medium_risk_passengers', 0):,}"},
            {'Метрика': 'Низкий риск (0-10)', 'Значение': f"{risk_stats.get('low_risk_passengers', 0):,}"}
        ]

        return html.Table([
            html.Thead([
                html.Tr([html.Th('Метрика', style={'padding': '10px'}),
                         html.Th('Значение', style={'padding': '10px'})])
            ], style={'backgroundColor': '#f8f9fa'}),
            html.Tbody([
                html.Tr([
                    html.Td(item['Метрика'], style={'padding': '10px', 'borderBottom': '1px solid #ddd'}),
                    html.Td(item['Значение'], style={'padding': '10px', 'borderBottom': '1px solid #ddd'})
                ]) for item in stats_data
            ])
        ], style={'width': '100%', 'border': '1px solid #ddd', 'borderCollapse': 'collapse'})

    def create_top_risky_table(self):
        """Таблица топ подозрительных пассажиров"""
        if 'top_risky' not in self.data_files or self.data_files['top_risky'].empty:
            return html.P("Нет данных о подозрительных пассажирах")

        df = self.data_files['top_risky'].head(10)

        return html.Table([
            html.Thead([
                html.Tr([
                    html.Th('Пассажир', style={'padding': '8px'}),
                    html.Th('Риск', style={'padding': '8px'}),
                    html.Th('Перелеты', style={'padding': '8px'}),
                    html.Th('Флаги риска', style={'padding': '8px'})
                ])
            ], style={'backgroundColor': '#f8f9fa'}),
            html.Tbody([
                html.Tr([
                    html.Td(row['PassengerName'], style={'padding': '8px', 'borderBottom': '1px solid #ddd'}),
                    html.Td(row['RiskScore'], style={
                        'padding': '8px',
                        'borderBottom': '1px solid #ddd',
                        'color': 'red' if row['RiskScore'] > 50 else 'orange'
                    }),
                    html.Td(row['FlightCount'], style={'padding': '8px', 'borderBottom': '1px solid #ddd'}),
                    html.Td(str(row['RiskFlags']) if pd.notna(row['RiskFlags']) else '—',
                            style={'padding': '8px', 'borderBottom': '1px solid #ddd'})
                ]) for _, row in df.iterrows()
            ])
        ], style={'width': '100%', 'border': '1px solid #ddd', 'borderCollapse': 'collapse', 'fontSize': '12px'})

    def create_layout(self):
        """Создание layout дашборда"""
        if not DASH_AVAILABLE:
            return html.Div([html.H1("Dash не установлен")])

        return html.Div([
            # Заголовок
            html.Div([
                html.H1("📊 ДАШБОРД АНАЛИЗА ПАССАЖИРОВ",
                        style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '10px'}),
                html.P("Комплексная визуализация результатов анализа пассажирских данных",
                       style={'textAlign': 'center', 'color': '#7f8c8d', 'marginBottom': '30px'})
            ], style={'marginBottom': '30px'}),

            # KPI метрики
            self.create_kpi_cards(),

            # Вкладки для разных разделов анализа
            dcc.Tabs(id="analysis-tabs", value='tab-overview', children=[
                # Вкладка обзора
                dcc.Tab(label='📈 ОБЗОР', value='tab-overview', children=[
                    html.Div([
                        html.Div([
                            html.H4("📊 РАСПРЕДЕЛЕНИЕ ОЦЕНОК РИСКА", style={'color': '#2c3e50'}),
                            dcc.Graph(figure=self.create_risk_distribution_chart()),

                            html.H4("🎯 РАСПРЕДЕЛЕНИЕ ПРОГРАММ ЛОЯЛЬНОСТИ",
                                    style={'color': '#2c3e50', 'marginTop': '30px'}),
                            dcc.Graph(figure=self.create_bonus_distribution_chart())
                        ], className='six columns'),

                        html.Div([
                            html.H4("📈 ОСНОВНАЯ СТАТИСТИКА", style={'color': '#2c3e50'}),
                            self.create_stats_table(),

                            html.H4("🔝 ТОП-10 ПОДОЗРИТЕЛЬНЫХ ПАССАЖИРОВ",
                                    style={'color': '#2c3e50', 'marginTop': '30px'}),
                            self.create_top_risky_table()
                        ], className='six columns')
                    ], className='row', style={'padding': '20px'})
                ]),

                # Вкладка рисков
                dcc.Tab(label='⚠️ АНАЛИЗ РИСКОВ', value='tab-risks', children=[
                    html.Div([
                        html.Div([
                            html.H4("📈 ДЕТАЛЬНОЕ РАСПРЕДЕЛЕНИЕ РИСКОВ", style={'color': '#2c3e50'}),
                            dcc.Graph(figure=self.create_risk_distribution_chart()),

                            html.H4("🎯 КАТЕГОРИИ РИСКА", style={'color': '#2c3e50', 'marginTop': '30px'}),
                            dcc.Graph(figure=self.create_risk_categories_chart())
                        ], className='six columns'),

                        html.Div([
                            html.H4("📊 СТАТИСТИКА ПЕРЕЛЕТОВ ПО МЕСЯЦАМ", style={'color': '#2c3e50'}),
                            dcc.Graph(figure=self.create_monthly_flights_chart()),

                            html.H4("🌤️ ПЕРЕЛЕТЫ ПО СЕЗОНАМ", style={'color': '#2c3e50', 'marginTop': '30px'}),
                            dcc.Graph(figure=self.create_seasonal_chart())
                        ], className='six columns')
                    ], className='row', style={'padding': '20px'})
                ]),

                # Вкладка перелетов
                dcc.Tab(label='✈️ АНАЛИЗ ПЕРЕЛЕТОВ', value='tab-flights', children=[
                    html.Div([
                        html.Div([
                            html.H4("✈️ ТОП МЕЖДУНАРОДНЫХ МАРШРУТОВ", style={'color': '#2c3e50'}),
                            dcc.Graph(figure=self.create_international_routes_chart()),

                            html.H4("📅 ПЕРЕЛЕТЫ ПО ДНЯМ НЕДЕЛИ", style={'color': '#2c3e50', 'marginTop': '30px'}),
                            dcc.Graph(figure=self.create_daily_flights_chart())
                        ], className='six columns'),

                        html.Div([
                            html.H4("📊 СТАТИСТИКА ПЕРЕЛЕТОВ ПО МЕСЯЦАМ", style={'color': '#2c3e50'}),
                            dcc.Graph(figure=self.create_monthly_flights_chart()),

                            html.H4("🌤️ СЕЗОННЫЕ ПАТТЕРНЫ", style={'color': '#2c3e50', 'marginTop': '30px'}),
                            dcc.Graph(figure=self.create_seasonal_chart())
                        ], className='six columns')
                    ], className='row', style={'padding': '20px'})
                ])
            ]),

            # Футер
            html.Div([
                html.Hr(),
                html.P(
                    f"Дашборд анализа пассажирских данных | Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                    style={'textAlign': 'center', 'color': '#95a5a6', 'fontSize': '12px'})
            ], style={'marginTop': '50px'})
        ], style={'padding': '20px', 'fontFamily': 'Arial, sans-serif'})

    def generate_static_report(self):
        """Генерация статического HTML отчета"""
        if not PLOTLY_AVAILABLE:
            print("Plotly не установлен, генерация статического отчета невозможна")
            return

        print("Генерация статического отчета...")

        # Создаем HTML с графиками
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Анализ пассажиров - Статический отчет</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .kpi-container {{ display: flex; justify-content: space-around; margin-bottom: 30px; }}
                .kpi-card {{ padding: 20px; background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center; }}
                .row {{ display: flex; margin-bottom: 30px; }}
                .col {{ flex: 1; padding: 10px; }}
                .chart {{ margin-bottom: 30px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>📊 ДАШБОРД АНАЛИЗА ПАССАЖИРОВ</h1>
                <p>Статический отчет | Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
        """

        # Добавляем графики - исправленный вызов методов
        chart_methods = [
            (self.create_risk_distribution_chart, 'Распределение оценок риска'),
            (self.create_bonus_distribution_chart, 'Распределение программ лояльности'),
            (self.create_monthly_flights_chart, 'Перелеты по месяцам'),
            (self.create_seasonal_chart, 'Перелеты по сезонам'),
            (self.create_risk_categories_chart, 'Категории риска'),
            (self.create_international_routes_chart, 'Международные маршруты'),
            (self.create_daily_flights_chart, 'Перелеты по дням недели')
        ]

        for i, (chart_method, title) in enumerate(chart_methods):
            if i % 2 == 0:
                html_content += '<div class="row">'

            fig = chart_method()
            if hasattr(fig, 'to_html'):
                html_content += f'<div class="col"><div class="chart"><h3>{title}</h3>{fig.to_html(full_html=False, include_plotlyjs="cdn")}</div></div>'

            if i % 2 == 1 or i == len(chart_methods) - 1:
                html_content += '</div>'

        html_content += "</body></html>"

        # Сохраняем HTML файл
        report_path = os.path.join(self.analysis_results_dir, 'static_report.html')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        print(f"✓ Статический отчет сохранен: {report_path}")

    def run_dashboard(self, debug=True, port=8050):
        """Запуск дашборда"""
        if not DASH_AVAILABLE:
            print("Dash не установлен. Запуск дашборда невозможен.")
            print("Установите: pip install dash")
            return

        print(f"🚀 Запуск дашборда на http://localhost:{port}")
        # Исправленный вызов метода run
        self.app.run(debug=debug, port=port)


def main():
    """Основная функция запуска"""
    dashboard = PassengerAnalysisDashboard()

    # Генерируем статический отчет
    dashboard.generate_static_report()

    # Запускаем интерактивный дашборд
    dashboard.run_dashboard()


if __name__ == "__main__":
    main()