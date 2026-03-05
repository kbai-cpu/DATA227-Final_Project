import altair as alt
import pandas as pd

def base_theme():
    return {
        "config": {
            "view": {"stroke": None},
            "axis": {"labelFontSize": 12, "titleFontSize": 14},
            "legend": {"labelFontSize": 12, "titleFontSize": 14},
        }
    }

def chart_vis1_top20_streams(top20_songs: pd.DataFrame, us_data_20: pd.DataFrame) -> alt.Chart:
    rainbow_20 = [
        "#FF0000", "#FF8C00", "#FFD700", "#B8860B", "#9ACD32",
        "#5F9EA0", "#006600", "#00FFFF", "#0000FF", "#87CEFA",
        "#8800FF", "#FF00FF", "#D8BFD8", "#8B0000", "#FFDAB9",
        "#003380", "#FF99CC", "#AAFF00", "#000000", "#DCDCDC",
    ]

    avg = top20_songs['total_streams_mio'].mean()

    date_min = int(us_data_20['date'].min().timestamp() * 1000)
    date_max = int(us_data_20['date'].max().timestamp() * 1000)

    selection = alt.selection_point(fields=['title'], on='click', empty=True)
    brush = alt.selection_interval(encodings=['x'], value={'x': [date_min, date_max]})

    bars = alt.Chart(top20_songs).mark_bar().encode(
        x=alt.X('total_streams_mio:Q', title='Total Streams (Millions)'),
        y=alt.Y('title:N', sort='-x', title='Song', axis=alt.Axis(labelLimit=1000)),
        color=alt.condition(
            selection,
            alt.Color('total_streams_mio:Q', scale=alt.Scale(scheme='reds')),
            alt.value('lightgray')
        ),
        tooltip=[
            alt.Tooltip('title:N', title='Song'),
            alt.Tooltip('total_streams_mio:Q', title='Streams (Millions)')
        ]
    ).add_params(selection)

    mean_line = alt.Chart(top20_songs).mark_rule(
        color='red',
        strokeDash=[5, 5]
    ).encode(
        x=alt.datum(avg)
    )

    mean_text = alt.Chart().mark_text(
        align='left',
        baseline='bottom',
        dx=5,
        dy=-5,
        color='red',
    ).encode(
        x=alt.datum(avg),
        y=alt.value(0),
        text=alt.value(f"Mean = {avg:.2f} million streams")
    )

    rank_chart_us_smooth = alt.Chart(us_data_20).mark_line(strokeWidth=2, opacity=0.8).encode(
        x=alt.X(
            'date:T',
            title='Date',
            axis=alt.Axis(format='%Y-%m')
        ),
        y=alt.Y(
            'rolling_rank:Q',
            title='7-Day Rolling Rank',
            scale=alt.Scale(domain=[200, 1])
        ),
        color=alt.Color(
            'title:N',
            title='Song',
            scale=alt.Scale(range=rainbow_20),
            legend=alt.Legend(
                orient='right',
                direction='vertical',
                labelLimit=700,
                symbolType='stroke',
                labelFontSize=14,
                titleFontSize=16,
                symbolSize=500,
                symbolStrokeWidth=5
            )
        ),
        opacity=alt.condition(
            selection,
            alt.value(1),
            alt.value(0.08)
        ),
        tooltip=[
            alt.Tooltip('date:T', format='%Y-%m-%d'),
            alt.Tooltip('title:N', title='Song'),
            alt.Tooltip('rolling_rank:Q', title='Rolling Rank', format='.1f')
        ]
    ).transform_filter(
        brush
    ).add_params(
        selection
    ).properties(
        width=1100,
        height=400,
        title=alt.TitleParams(
            text='Smoothed Rank Trajectory of Song(s) (U.S. Chart)',
            fontSize=16,
            anchor='middle'
        )
    )

    overview = alt.Chart(us_data_20).mark_line(opacity=0.3).encode(
        x=alt.X('date:T', title=None),
        y=alt.Y('rolling_rank:Q', title=None),
    ).properties(
        width=1100,
        height=80
    ).add_params(brush)

    bars_layered = (bars + mean_line + mean_text).properties(
        width=700,
        height=400,
        title=alt.TitleParams(
            text='Top 20 Songs by Total Streams (Millions)',
            fontSize=16,
            anchor='middle'
        )
    )

    vis_1 = (bars_layered) | (rank_chart_us_smooth & overview)
    return vis_1

def chart_vis2_decay_curve(top20_songs: pd.DataFrame, us_data_20: pd.DataFrame) -> alt.Chart:
    top6_titles = top20_songs.head(6)['title'].tolist()
    top6_data = us_data_20[us_data_20['title'].isin(top6_titles)].copy()

    top6_data['first_date'] = top6_data.groupby('title')['date'].transform('min')
    top6_data['days_since_debut'] = (top6_data['date'] - top6_data['first_date']).dt.days
    top6_data = top6_data[top6_data['days_since_debut'] <= 800]

    bl_data = top6_data[top6_data['title'] == 'Blinding Lights']
    peers_data = top6_data[top6_data['title'] != 'Blinding Lights']

    label_data = top6_data.sort_values('days_since_debut').groupby('title').tail(1)
    label_up   = label_data[label_data['title'] == 'Dance Monkey']
    label_down = label_data[label_data['title'] == 'Shape of You']
    label_bg   = label_data[label_data['title'] == 'bad guy']
    label_rest = label_data[~label_data['title'].isin(['Dance Monkey', 'Shape of You', 'bad guy'])]

    def make_label(data, dy=0):
        is_bl = len(data) == 1 and data['title'].iloc[0] == 'Blinding Lights'
        color = '#E63946' if is_bl else '#999999'
        return alt.Chart(data).mark_text(align='left', dx=6, dy=dy, fontSize=11, color=color).encode(
            x='days_since_debut:Q',
            y='rolling_rank:Q',
            text='title:N'
        )

    label_layers = (
        make_label(label_up, dy=-10) +
        make_label(label_down, dy=10) +
        make_label(label_bg, dy=-8) +
        alt.layer(*[make_label(label_rest[label_rest['title'] == t]) for t in label_rest['title']])
    )

    peer_lines = alt.Chart(peers_data).mark_line(strokeWidth=1.5, opacity=0.5, color='#d3d3d3').encode(
        x=alt.X('days_since_debut:Q', title='Days Since Chart Debut', scale=alt.Scale(domain=[0, 800])),
        y=alt.Y('rolling_rank:Q', title='7-Day Rolling Rank', scale=alt.Scale(domain=[200, 1])),
        detail='title:N',
        tooltip=[
            alt.Tooltip('title:N', title='Song'),
            alt.Tooltip('days_since_debut:Q', title='Days Since Debut'),
            alt.Tooltip('rolling_rank:Q', title='Rolling Rank', format='.1f')
        ]
    )

    bl_line = alt.Chart(bl_data).mark_line(strokeWidth=3, color='#E63946').encode(
        x=alt.X('days_since_debut:Q', scale=alt.Scale(domain=[0, 800])),
        y=alt.Y('rolling_rank:Q'),
        tooltip=[
            alt.Tooltip('title:N', title='Song'),
            alt.Tooltip('days_since_debut:Q', title='Days Since Debut'),
            alt.Tooltip('rolling_rank:Q', title='Rolling Rank', format='.1f')
        ]
    )

    return (peer_lines + bl_line + label_layers).properties(
        width=900,
        height=450,
        title=alt.TitleParams(
            text='The Decay Curve: Blinding Lights vs. the Next Top 5 (U.S. Chart)',
            fontSize=16,
            anchor='middle'
        )
    )


def chart_vis4_reentry(us_data_20: pd.DataFrame) -> alt.Chart:
    def get_top10_runs(group, gap_days=14):
        top10_dates = group[group['rank'] <= 10]['date'].sort_values().reset_index(drop=True)
        if len(top10_dates) == 0:
            return []
        runs = []
        run_start = top10_dates.iloc[0]
        prev = top10_dates.iloc[0]
        for d in top10_dates.iloc[1:]:
            if (d - prev).days > gap_days:
                runs.append({'start': run_start, 'end': prev})
                run_start = d
            prev = d
        runs.append({'start': run_start, 'end': prev})
        return runs

    all_runs = []
    for title, group in us_data_20.groupby('title'):
        for run in get_top10_runs(group):
            all_runs.append({'title': title, **run})

    runs_df = pd.DataFrame(all_runs)
    runs_df['duration_days'] = (runs_df['end'] - runs_df['start']).dt.days + 1
    run_counts = runs_df.groupby('title').size().reset_index(name='n_runs')
    runs_df = runs_df.merge(run_counts, on='title')

    sort_order = (
        runs_df.drop_duplicates('title')
        .sort_values('n_runs', ascending=False)['title']
        .tolist()
    )

    bars = alt.Chart(runs_df).mark_bar(height=16, cornerRadiusEnd=3).encode(
        x=alt.X('start:T', title='Date', axis=alt.Axis(format='%Y-%m')),
        x2='end:T',
        y=alt.Y('title:N', sort=sort_order, title='Song', axis=alt.Axis(labelLimit=300)),
        color=alt.condition(
            alt.datum.title == 'Blinding Lights',
            alt.value('#E63946'),
            alt.value('#b0b0b0')
        ),
        opacity=alt.condition(
            alt.datum.title == 'Blinding Lights',
            alt.value(1.0),
            alt.value(0.65)
        ),
        tooltip=[
            alt.Tooltip('title:N', title='Song'),
            alt.Tooltip('start:T', title='Run Start', format='%Y-%m-%d'),
            alt.Tooltip('end:T', title='Run End', format='%Y-%m-%d'),
            alt.Tooltip('duration_days:Q', title='Duration (days)'),
            alt.Tooltip('n_runs:Q', title='Total Top-10 Runs'),
        ]
    )

    label_df = runs_df.sort_values('end').groupby('title').last().reset_index()
    labels = alt.Chart(label_df).mark_text(align='left', dx=6, fontSize=11).encode(
        x='end:T',
        y=alt.Y('title:N', sort=sort_order),
        text=alt.Text('n_runs:Q', format='d'),
        color=alt.condition(
            alt.datum.title == 'Blinding Lights',
            alt.value('#E63946'),
            alt.value('#888888')
        )
    )

    return (bars + labels).properties(
        width=900,
        height=520,
        title=alt.TitleParams(
            text='Top-10 Runs per Song (U.S. Chart) — Gaps > 14 Days Count as a New Run',
            fontSize=16,
            anchor='middle'
        )
    )


def chart_feature_importance(top500_full: pd.DataFrame) -> alt.Chart:
    from sklearn.preprocessing import StandardScaler
    import statsmodels.api as sm

    features = ['danceability', 'energy', 'loudness', 'speechiness', 'acousticness', 'valence', 'tempo']

    X = top500_full[features].reset_index(drop=True)
    y = top500_full['popularity'].reset_index(drop=True)

    scaler = StandardScaler()
    X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=X.columns)
    X_scaled = sm.add_constant(X_scaled)

    model = sm.OLS(y, X_scaled).fit()

    coef_df = model.params.drop('const').reset_index()
    coef_df.columns = ['feature', 'coefficient']
    coef_df['abs_coef'] = coef_df['coefficient'].abs()
    coef_df = coef_df.sort_values('abs_coef', ascending=True)

    return alt.Chart(coef_df).mark_bar(size=16).encode(
        x=alt.X('abs_coef:Q',
                title='Standardized Coefficient Magnitude',
                axis=alt.Axis(grid=False)),
        y=alt.Y('feature:N', sort='-x', title=None),
        color=alt.Color('abs_coef:Q', scale=alt.Scale(scheme='reds'), legend=None),
        tooltip=[
            alt.Tooltip('feature:N', title='Feature'),
            alt.Tooltip('coefficient:Q', format='.3f', title='Coefficient')
        ]
    ).properties(
        title=alt.TitleParams(
            text='Which Musical Features Best Predict Popularity?',
            fontSize=16,
            anchor='middle'
        ),
        width=700,
        height=380
    )


def chart_ridge_features(features_clean: pd.DataFrame) -> alt.Chart:
    features_of_interest = ['danceability', 'energy', 'loudness', 'speechiness', 'acousticness', 'valence', 'tempo']

    top20_by_popularity = features_clean.nlargest(20, 'popularity')
    bl_row = features_clean[
        (features_clean['track_name'] == 'Blinding Lights') &
        (features_clean['artists'] == 'The Weeknd')
    ]
    top20_by_popularity = pd.concat([top20_by_popularity, bl_row]).drop_duplicates(subset='track_name').reset_index(drop=True)

    fc = top20_by_popularity[['track_name', 'artists'] + features_of_interest].copy()
    min_vals = fc[features_of_interest].min()
    max_vals = fc[features_of_interest].max()
    fc[features_of_interest] = (fc[features_of_interest] - min_vals) / (max_vals - min_vals)

    fc_long = fc.melt(id_vars=['track_name', 'artists'], var_name='feature', value_name='value')

    step = 50
    overlap = 1.5

    density = alt.Chart(fc_long, height=step, width=600).transform_density(
        'value',
        as_=['value', 'density'],
        groupby=['feature'],
        extent=[0, 1]
    ).transform_calculate(
        fill_color="datum.feature === 'tempo' ? '#c30010' : datum.feature === 'danceability' ? '#FFC30B' : '#cccccc'",
        fill_opacity="datum.feature === 'tempo' || datum.feature === 'danceability' ? 0.35 : 0.8"
    ).mark_area(
        interpolate='monotone',
        stroke='white',
        strokeWidth=0.5
    ).encode(
        x=alt.X('value:Q', title='Normalized Feature Value (0–1)', axis=alt.Axis(format='.1f')),
        y=alt.Y('density:Q', scale=alt.Scale(range=[step, -step * overlap]), axis=None),
        fill=alt.Color('fill_color:N', scale=None),
        fillOpacity=alt.FillOpacity('fill_opacity:Q', scale=alt.Scale(domain=[0, 1], range=[0, 1]))
    )

    bl_rule = alt.Chart(fc_long, height=step, width=600).transform_filter(
        (alt.datum.track_name == 'Blinding Lights') & (alt.datum.artists == 'The Weeknd')
    ).transform_calculate(
        stroke_color="datum.feature === 'tempo' ? '#c30010' : datum.feature === 'danceability' ? '#FFC30B' : 'black'",
        stroke_width="datum.feature === 'tempo' || datum.feature === 'danceability' ? 5 : 2",
        stroke_dash="datum.feature === 'tempo' || datum.feature === 'danceability' ? 'solid' : 'dashed'"
    ).mark_rule().encode(
        x='value:Q',
        color=alt.Color('stroke_color:N', scale=None),
        strokeWidth=alt.StrokeWidth('stroke_width:Q', scale=alt.Scale(domain=[0, 10], range=[0, 10]), legend=None),
        strokeDash=alt.StrokeDash('stroke_dash:N', scale=alt.Scale(
            domain=['solid', 'dashed'],
            range=[[1, 0], [4, 2]]
        ), legend=None)
    )

    feature_order = ['tempo', 'energy', 'loudness', 'speechiness', 'valence', 'acousticness', 'danceability']

    ridge_base = alt.layer(density, bl_rule).facet(
        row=alt.Row(
            'feature:N',
            sort=feature_order,
            title=None,
            header=alt.Header(labelAngle=0, labelAlign='left', labelFontSize=12, labelPadding=15)
        )
    ).properties(
        title=alt.TitleParams(
            text='Distribution of Musical Features — Top 20 Songs by Popularity',
            fontSize=16,
            anchor='middle'
        ),
        bounds='flush'
    )

    legend_df = pd.DataFrame({
        'y': [3, 2, 1],
        'color': ['#c30010', '#FFC30B', 'black'],
        'label': [
            'Blinding Lights — tempo',
            'Blinding Lights — danceability',
            'Blinding Lights — all other features'
        ],
        'is_solid': [True, True, False]
    })

    leg_lines = alt.Chart(legend_df).mark_rule(strokeWidth=2.5).encode(
        y=alt.Y('y:O', axis=None),
        color=alt.Color('color:N', scale=None),
        strokeDash=alt.condition(
            alt.datum.is_solid,
            alt.value([1, 0]),
            alt.value([4, 2])
        ),
        x=alt.value(0),
        x2=alt.value(25)
    )

    leg_text = alt.Chart(legend_df).mark_text(
        align='left', fontSize=11, baseline='middle'
    ).encode(
        y=alt.Y('y:O', axis=None),
        text='label:N',
        x=alt.value(32)
    )

    legend = (leg_lines + leg_text).properties(
        width=600,
        height=40,
        title=alt.TitleParams('Legend', fontSize=13, anchor='start', dy=-5)
    )

    return alt.vconcat(ridge_base, legend, spacing=8).configure_facet(
        spacing=0
    ).configure_view(
        stroke=None
    )


def chart_bl_feature_deviation(features_clean: pd.DataFrame) -> alt.Chart:
    features_of_interest = ['danceability', 'energy', 'loudness', 'speechiness', 'acousticness', 'valence', 'tempo']

    top20 = features_clean.nlargest(20, 'popularity')
    bl_row = features_clean[
        (features_clean['track_name'] == 'Blinding Lights') &
        (features_clean['artists'] == 'The Weeknd')
    ]
    top20 = pd.concat([top20, bl_row]).drop_duplicates(subset='track_name').reset_index(drop=True)

    fc = top20[['track_name', 'artists'] + features_of_interest].copy()
    min_vals = fc[features_of_interest].min()
    max_vals = fc[features_of_interest].max()
    fc[features_of_interest] = (fc[features_of_interest] - min_vals) / (max_vals - min_vals)

    bl = fc[(fc['track_name'] == 'Blinding Lights') & (fc['artists'] == 'The Weeknd')].iloc[0]
    means = fc[features_of_interest].mean()

    dev_df = pd.DataFrame({
        'feature': features_of_interest,
        'deviation': [bl[f] - means[f] for f in features_of_interest]
    })
    highlighted = {'tempo', 'danceability'}

    def bar_color(row):
        if row['feature'] in highlighted:
            return '#c30010' if row['deviation'] >= 0 else '#FFC30B'
        return '#cccccc'

    dev_df['color'] = dev_df.apply(bar_color, axis=1)

    bars = alt.Chart(dev_df).mark_bar().encode(
        x=alt.X('deviation:Q',
                title='Deviation from Top-20 Mean (normalized)',
                axis=alt.Axis(format='.2f'),
                scale=alt.Scale(domain=[-0.6, 0.6])),
        y=alt.Y('feature:N', sort='-x', title=None),
        color=alt.Color('color:N', scale=None, legend=None),
        tooltip=[
            alt.Tooltip('feature:N', title='Feature'),
            alt.Tooltip('deviation:Q', title='Deviation', format='+.3f')
        ]
    )

    rule = alt.Chart(pd.DataFrame({'x': [0]})).mark_rule(
        color='black', strokeWidth=1
    ).encode(x='x:Q')

    return (bars + rule).properties(
        width='container',
        height=500,
        title=alt.TitleParams(
            text='Blinding Lights vs. Top-20 Average',
            fontSize=14,
            anchor='middle'
        )
    )


