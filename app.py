import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.power import NormalIndPower

app = dash.Dash(__name__)

app.layout = html.Div([

    html.H2("A/B Test Analysis Engine",
            style={'textAlign': 'center', 'fontFamily': 'Arial', 'marginBottom': '5px'}),
    html.P("Adjust parameters to explore how sample size and effect size affect statistical significance.",
           style={'textAlign': 'center', 'fontFamily': 'Arial', 'color': '#666', 'marginBottom': '25px'}),

    # controls
    html.Div([
        html.Div([
            html.Label("Baseline Conversion Rate (%)", style={'fontWeight': 'bold', 'fontFamily': 'Arial'}),
            dcc.Slider(id='baseline', min=1, max=30, step=0.5, value=9.6,
                       marks={i: f'{i}%' for i in range(0, 31, 5)},
                       tooltip={'placement': 'bottom', 'always_visible': True}),
        ], style={'marginBottom': '20px'}),

        html.Div([
            html.Label("Treatment Conversion Rate (%)", style={'fontWeight': 'bold', 'fontFamily': 'Arial'}),
            dcc.Slider(id='treatment_rate', min=1, max=40, step=0.5, value=11.3,
                       marks={i: f'{i}%' for i in range(0, 41, 5)},
                       tooltip={'placement': 'bottom', 'always_visible': True}),
        ], style={'marginBottom': '20px'}),

        html.Div([
            html.Label("Sample Size per Group", style={'fontWeight': 'bold', 'fontFamily': 'Arial'}),
            dcc.Slider(id='sample_size', min=500, max=20000, step=500, value=4720,
                       marks={i: f'{i:,}' for i in range(0, 20001, 5000)},
                       tooltip={'placement': 'bottom', 'always_visible': True}),
        ], style={'marginBottom': '20px'}),

        html.Div([
            html.Label("Significance Level (α)", style={'fontWeight': 'bold', 'fontFamily': 'Arial'}),
            dcc.Dropdown(id='alpha',
                         options=[{'label': '0.01 (99% confidence)', 'value': 0.01},
                                  {'label': '0.05 (95% confidence)', 'value': 0.05},
                                  {'label': '0.10 (90% confidence)', 'value': 0.10}],
                         value=0.05, clearable=False),
        ], style={'marginBottom': '30px'}),

    ], style={'width': '60%', 'margin': '0 auto', 'padding': '20px',
              'backgroundColor': '#f9f9f9', 'borderRadius': '8px'}),

    # result banner
    html.Div(id='result_banner',
             style={'textAlign': 'center', 'margin': '20px auto', 'width': '60%',
                    'padding': '15px', 'borderRadius': '8px', 'fontFamily': 'Arial',
                    'fontSize': '18px', 'fontWeight': 'bold'}),

    # kpi cards
    html.Div(id='kpi_cards',
             style={'display': 'flex', 'justifyContent': 'center',
                    'gap': '15px', 'margin': '10px auto 25px', 'width': '80%',
                    'flexWrap': 'wrap'}),

    # charts
    html.Div([
        html.Div([dcc.Graph(id='conversion_chart')],  style={'width': '48%'}),
        html.Div([dcc.Graph(id='ci_chart')],           style={'width': '48%'}),
    ], style={'display': 'flex', 'justifyContent': 'center', 'gap': '2%',
              'width': '95%', 'margin': '0 auto 20px'}),

    html.Div([
        html.Div([dcc.Graph(id='power_chart')],        style={'width': '48%'}),
        html.Div([dcc.Graph(id='sample_size_chart')],  style={'width': '48%'}),
    ], style={'display': 'flex', 'justifyContent': 'center', 'gap': '2%',
              'width': '95%', 'margin': '0 auto 20px'}),

], style={'backgroundColor': '#ffffff', 'minHeight': '100vh', 'paddingBottom': '40px'})


def kpi_card(label, value, color='#2196F3'):
    return html.Div([
        html.P(label, style={'margin': '0', 'fontSize': '12px', 'color': '#666'}),
        html.P(value, style={'margin': '0', 'fontSize': '22px', 'fontWeight': 'bold', 'color': color}),
    ], style={'backgroundColor': '#f0f4ff', 'borderRadius': '8px',
              'padding': '12px 20px', 'textAlign': 'center', 'minWidth': '140px'})


@app.callback(
    Output('result_banner',    'children'),
    Output('result_banner',    'style'),
    Output('kpi_cards',        'children'),
    Output('conversion_chart', 'figure'),
    Output('ci_chart',         'figure'),
    Output('power_chart',      'figure'),
    Output('sample_size_chart','figure'),
    Input('baseline',          'value'),
    Input('treatment_rate',    'value'),
    Input('sample_size',       'value'),
    Input('alpha',             'value'),
)
def update_dashboard(baseline, treatment_rate, sample_size, alpha):
    ctrl_rate = baseline / 100
    trt_rate  = treatment_rate / 100
    n         = int(sample_size)

    np.random.seed(42)
    ctrl_conv = int(round(ctrl_rate * n))
    trt_conv  = int(round(trt_rate  * n))

    # z-test
    count       = np.array([trt_conv, ctrl_conv])
    nobs        = np.array([n, n])
    z_stat, p   = proportions_ztest(count, nobs)
    significant = p < alpha
    lift        = (trt_rate - ctrl_rate) / ctrl_rate * 100

    # confidence interval
    se       = np.sqrt(ctrl_rate*(1-ctrl_rate)/n + trt_rate*(1-trt_rate)/n)
    z_crit   = 1.96 if alpha == 0.05 else (2.576 if alpha == 0.01 else 1.645)
    ci_lower = (trt_rate - ctrl_rate) - z_crit * se
    ci_upper = (trt_rate - ctrl_rate) + z_crit * se

    # power
    effect_size = abs(trt_rate - ctrl_rate) / np.sqrt(
        (ctrl_rate*(1-ctrl_rate) + trt_rate*(1-trt_rate)) / 2
    ) if trt_rate != ctrl_rate else 0.001
    pa    = NormalIndPower()
    power = pa.solve_power(effect_size=effect_size, nobs1=n, alpha=alpha, alternative='two-sided')

    # result banner
    if significant:
        banner_text  = f"SIGNIFICANT — Ship the treatment (p={p:.4f}, lift={lift:.1f}%)"
        banner_style = {'textAlign': 'center', 'margin': '20px auto', 'width': '60%',
                        'padding': '15px', 'borderRadius': '8px', 'fontFamily': 'Arial',
                        'fontSize': '18px', 'fontWeight': 'bold',
                        'backgroundColor': '#e8f5e9', 'color': '#2e7d32', 'border': '2px solid #4CAF50'}
    else:
        banner_text  = f"NOT SIGNIFICANT — Keep running the test (p={p:.4f}, lift={lift:.1f}%)"
        banner_style = {'textAlign': 'center', 'margin': '20px auto', 'width': '60%',
                        'padding': '15px', 'borderRadius': '8px', 'fontFamily': 'Arial',
                        'fontSize': '18px', 'fontWeight': 'bold',
                        'backgroundColor': '#fff3e0', 'color': '#e65100', 'border': '2px solid #FF9800'}

    # kpi cards
    cards = [
        kpi_card("Control Rate",   f"{ctrl_rate*100:.1f}%"),
        kpi_card("Treatment Rate", f"{trt_rate*100:.1f}%",  '#4CAF50'),
        kpi_card("Relative Lift",  f"{lift:.1f}%",          '#4CAF50' if lift > 0 else '#f44336'),
        kpi_card("P-Value",        f"{p:.4f}",              '#4CAF50' if significant else '#f44336'),
        kpi_card("Power",          f"{power*100:.1f}%",     '#4CAF50' if power >= 0.8 else '#FF9800'),
    ]

    # chart 1 — conversion rates
    fig1 = go.Figure()
    fig1.add_trace(go.Bar(x=['Control', 'Treatment'],
                          y=[ctrl_rate*100, trt_rate*100],
                          marker_color=['#2196F3', '#4CAF50'],
                          text=[f'{ctrl_rate*100:.1f}%', f'{trt_rate*100:.1f}%'],
                          textposition='outside'))
    fig1.update_layout(title='Conversion Rate by Group', yaxis_title='Conversion Rate (%)',
                       yaxis_range=[0, max(trt_rate*100*1.3, 5)],
                       plot_bgcolor='white', paper_bgcolor='white',
                       font=dict(family='Arial'), height=320)
    fig1.update_xaxes(showgrid=False)
    fig1.update_yaxes(showgrid=True, gridcolor='#f0f0f0')

    # chart 2 — confidence interval
    diff = (trt_rate - ctrl_rate) * 100
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=[ci_lower*100, ci_upper*100], y=[0, 0],
        mode='lines', line=dict(color='#2196F3', width=6),
        name='95% CI'))
    fig2.add_trace(go.Scatter(
        x=[diff], y=[0],
        mode='markers', marker=dict(color='#4CAF50', size=14),
        name=f'Observed diff ({diff:.2f}%)'))
    fig2.add_vline(x=0, line_dash='dash', line_color='red', annotation_text='No effect')
    fig2.update_layout(title='Confidence Interval of Difference',
                       xaxis_title='Difference in Conversion Rate (%)',
                       plot_bgcolor='white', paper_bgcolor='white',
                       font=dict(family='Arial'), height=320,
                       yaxis=dict(showticklabels=False, showgrid=False),
                       showlegend=True)

    # chart 3 — power curve
    sizes  = np.arange(200, 20001, 200)
    powers = []
    for s in sizes:
        pw = pa.solve_power(effect_size=effect_size, nobs1=s, alpha=alpha, alternative='two-sided')
        powers.append(pw * 100)
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=sizes, y=powers, mode='lines',
                              line=dict(color='#2196F3', width=2), name='Power'))
    fig3.add_hline(y=80, line_dash='dash', line_color='green',
                   annotation_text='80% threshold')
    fig3.add_vline(x=n, line_dash='dash', line_color='orange',
                   annotation_text=f'n={n:,}')
    fig3.update_layout(title='Statistical Power vs Sample Size',
                       xaxis_title='Sample Size per Group',
                       yaxis_title='Power (%)', yaxis_range=[0, 105],
                       plot_bgcolor='white', paper_bgcolor='white',
                       font=dict(family='Arial'), height=320)
    fig3.update_yaxes(showgrid=True, gridcolor='#f0f0f0')

    # chart 4 — sample size needed by MDE
    mdes   = np.arange(0.02, 0.51, 0.01)
    ns     = []
    for mde in mdes:
        trt  = ctrl_rate * (1 + mde)
        if trt >= 1:
            ns.append(np.nan)
            continue
        es   = abs(trt - ctrl_rate) / np.sqrt(
            (ctrl_rate*(1-ctrl_rate) + trt*(1-trt)) / 2)
        ns.append(int(np.ceil(pa.solve_power(effect_size=es, alpha=alpha,
                                              power=0.80, alternative='two-sided'))))
    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(x=[m*100 for m in mdes], y=ns, mode='lines',
                              line=dict(color='#9C27B0', width=2),
                              name='Required n per group'))
    fig4.add_vline(x=lift, line_dash='dash', line_color='orange',
                   annotation_text=f'Current lift ({lift:.1f}%)')
    fig4.update_layout(title='Required Sample Size by Minimum Detectable Effect',
                       xaxis_title='Minimum Detectable Effect (%)',
                       yaxis_title='Sample Size per Group',
                       plot_bgcolor='white', paper_bgcolor='white',
                       font=dict(family='Arial'), height=320)
    fig4.update_yaxes(showgrid=True, gridcolor='#f0f0f0')

    return banner_text, banner_style, cards, fig1, fig2, fig3, fig4


if __name__ == '__main__':
    app.run(debug=True)