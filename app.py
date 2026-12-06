
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

df = pd.read_csv('/content/processed_unemployment_data.csv')

app = Dash(__name__)

countries = sorted(df['Country_Name'].unique())
years = sorted(df['Year'].unique())

app.layout = html.Div([

    html.H1(
        "Bangladesh & Global Unemployment Analytics Dashboard",
        style={'textAlign': 'center'}
    ),

    html.H3(
        "Unemployment Analysis (2010–2014)",
        style={'textAlign': 'center'}
    ),

    html.Hr(),

    html.Label("Select Countries"),

    dcc.Dropdown(
        id='country-dropdown',
        options=[
            {'label': c, 'value': c}
            for c in countries
        ],
        value=['Bangladesh'] if 'Bangladesh' in countries else countries[:5],
        multi=True
    ),

    html.Br(),

    html.Label("Select Year"),

    dcc.Slider(
        id='year-slider',
        min=min(years),
        max=max(years),
        step=1,
        value=max(years),
        marks={y: str(y) for y in years}
    ),

    html.Br(),

    html.Div(id='summary', style={
        'display': 'flex',
        'justifyContent': 'space-around',
        'fontSize': '20px',
        'fontWeight': 'bold'
    }),

    html.Br(),

    dcc.Graph(id='trend-chart'),

    dcc.Graph(id='comparison-chart'),

    dcc.Graph(id='distribution-chart'),

    dcc.Graph(id='map-chart')

], style={
    'padding': '25px',
    'backgroundColor': '#f5f6fa'
})


@app.callback(
    [
        Output('summary', 'children'),
        Output('trend-chart', 'figure'),
        Output('comparison-chart', 'figure'),
        Output('distribution-chart', 'figure'),
        Output('map-chart', 'figure')
    ],
    [
        Input('country-dropdown', 'value'),
        Input('year-slider', 'value')
    ]
)

def update_dashboard(selected_countries, selected_year):

    filtered = df[
        df['Country_Name'].isin(selected_countries)
    ]

    year_data = df[
        df['Year'] == selected_year
    ]

    average = year_data['Unemployment_Rate'].mean()

    highest = year_data['Unemployment_Rate'].max()

    lowest = year_data['Unemployment_Rate'].min()

    summary = [
        html.Div([
            html.H4("Average Rate"),
            html.P(f"{average:.2f}%")
        ]),
        html.Div([
            html.H4("Highest Rate"),
            html.P(f"{highest:.2f}%")
        ]),
        html.Div([
            html.H4("Lowest Rate"),
            html.P(f"{lowest:.2f}%")
        ])
    ]

    # 1. Unemployment Trend
    trend = px.line(
        filtered,
        x='Year',
        y='Unemployment_Rate',
        color='Country_Name',
        markers=True,
        title='Unemployment Trend by Country'
    )

    # 2. Country Comparison
    comparison_data = year_data.sort_values(
        'Unemployment_Rate',
        ascending=False
    ).head(10)

    comparison = px.bar(
        comparison_data,
        x='Country_Name',
        y='Unemployment_Rate',
        color='Unemployment_Rate',
        title=f'Top 10 Unemployment Countries ({selected_year})'
    )

    # 3. Unemployment Distribution
    distribution = px.histogram(
        year_data,
        x='Unemployment_Rate',
        nbins=20,
        title=f'Global Unemployment Distribution ({selected_year})'
    )

    # 4. Global Unemployment Map
    map_data = year_data.dropna(
        subset=['Country_Code', 'Unemployment_Rate']
    )

    map_fig = px.choropleth(
        map_data,
        locations='Country_Code',
        color='Unemployment_Rate',
        hover_name='Country_Name',
        locationmode='ISO-3',
        color_continuous_scale='Reds',
        title=f'Global Unemployment Map ({selected_year})'
    )

    map_fig.update_layout(
        geo=dict(showframe=False, showcoastlines=True)
    )

    return summary, trend, comparison, distribution, map_fig


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8050, debug=False)
