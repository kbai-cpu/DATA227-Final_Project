import streamlit as st
import pandas as pd
import numpy as np
from vega_datasets import data

@st.cache_data
def load_weather() -> pd.DataFrame:
    df = data.seattle_weather()
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    return df

@st.cache_data
def load_features_clean() -> pd.DataFrame:
    return pd.read_csv('/Users/kbai/Downloads/features_clean.csv')

@st.cache_data
def load_top500_full() -> pd.DataFrame:
    columns = ['title', 'rank', 'date', 'artist', 'region', 'chart', 'streams']
    df = pd.read_csv('/Users/kbai/Downloads/charts.csv', parse_dates=['date'], usecols=columns)
    df.dropna(inplace=True)

    region_songs = df[df['region'] != 'Global'].copy()
    region_songs['top10'] = region_songs['rank'] <= 10

    df_clean = df[df['chart'] != 'viral50']
    full_data = 365 * 5 * 200
    region_data_volume = np.round(df_clean['region'].value_counts() * 100 / full_data, 1)
    complete_regions = region_data_volume[region_data_volume >= 95].index.tolist()
    region_songs = region_songs[region_songs['region'].isin(complete_regions)]

    song_perf = region_songs.groupby('title', as_index=False).agg(
        total_streams_mio=('streams', 'sum'),
        days_in_charts=('rank', 'count'),
        days_in_top10=('top10', 'sum'),
    )
    song_perf['total_streams_mio'] = (song_perf['total_streams_mio'] / 1_000_000).round(2)
    song_perf = song_perf.sort_values('total_streams_mio', ascending=False).reset_index(drop=True)
    top500_songs = song_perf.head(500)

    top500_with_url = pd.read_csv('/Users/kbai/Downloads/top500_with_url.csv')
    top500_songs_with_url = top500_songs.merge(top500_with_url, on='title', how='left')
    top500_songs_with_url['track_id'] = top500_songs_with_url['url'].str.split('/').str[-1]

    features_clean = pd.read_csv('/Users/kbai/Downloads/features_clean.csv')
    return top500_songs_with_url.merge(features_clean, on='track_id', how='inner')

@st.cache_data
def load_spotify():
    columns = ['title', 'rank', 'date', 'artist', 'region', 'chart', 'streams']
    df = pd.read_csv('/Users/kbai/Downloads/charts.csv', parse_dates=['date'], usecols=columns)
    df.dropna(inplace=True)

    # Build region_songs before filtering viral50 — matches notebook cell 4 order
    region_songs = df[df['region'] != 'Global'].copy()
    region_songs['year'] = region_songs['date'].dt.year
    region_songs['month'] = region_songs['date'].dt.month
    region_songs['top10'] = region_songs['rank'] <= 10

    # Completeness is computed on viral50-filtered data — matches notebook cell 10→12 order
    df_clean = df[df['chart'] != 'viral50']
    full_data = 365 * 5 * 200
    region_data_volume = np.round(df_clean['region'].value_counts() * 100 / full_data, 1)
    complete_regions = region_data_volume[region_data_volume >= 95].index.tolist()
    region_songs = region_songs[region_songs['region'].isin(complete_regions)]

    # aggregate to top 20 songs by total streams
    song_perf = (
        region_songs.groupby('title', as_index=False)
        .agg(
            total_streams_mio=('streams', 'sum'),
            days_in_charts=('rank', 'count'),
            days_in_top10=('top10', 'sum'),
        )
    )
    song_perf['total_streams_mio'] = (song_perf['total_streams_mio'] / 1_000_000).round(2)
    song_perf = song_perf.sort_values('total_streams_mio', ascending=False).reset_index(drop=True)
    top20_songs = song_perf.head(20)

    # US rank data for those 20 songs, with 7-day rolling rank
    us_data_20 = region_songs[
        (region_songs['region'] == 'United States') &
        (region_songs['title'].isin(top20_songs['title']))
    ].copy()
    us_data_20 = us_data_20.sort_values(['title', 'date'])
    us_data_20['rolling_rank'] = (
        us_data_20
        .groupby('title')['rank']
        .transform(lambda x: x.rolling(window=7, min_periods=1).mean())
    )

    return top20_songs, us_data_20
