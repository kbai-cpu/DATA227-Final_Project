import streamlit as st
import altair as alt
from utils.io import load_spotify, load_features_clean, load_top500_full
from charts.charts import base_theme, chart_vis1_top20_streams, chart_vis2_decay_curve, chart_vis4_reentry, chart_feature_importance, chart_ridge_features, chart_bl_feature_deviation

st.set_page_config(page_title="Story", layout="wide")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,700;1,400&display=swap');
    html, body, [class*="css"], h1, h2, h3, h4, h5, h6, p, li, span, div, button, input, label {
        font-family: 'Lora', serif !important;
    }
    </style>
""", unsafe_allow_html=True)

alt.themes.register("project", base_theme)
alt.themes.enable("project")
alt.data_transformers.disable_max_rows()

top20_songs, us_data_20 = load_spotify()
features_clean = load_features_clean()
top500_full = load_top500_full()

st.title("The Anatomy of a Streaming Hit")
st.markdown(
    "**Central question:** *What separates a mega-hit from just a popular song on Spotify — "
    "and do total stream counts tell the whole story?*"
)

st.write(
    """
    Between 2017 and 2021, Spotify published daily Top 200 charts across dozens of countries,
    capturing the collective listening habits of hundreds of millions of users. In that span,
    a small cohort of songs accumulated streams in the billions. But raw stream counts are a blunt
    instrument: they conflate a song that briefly went viral with one that held its ground for
    *years*. To understand what truly made a song dominant, we need to look at both dimensions —
    how much it was streamed, and how it moved through the charts over time.
    """
)

st.header("1) Who dominated the charts?")
st.write(
    """
    The bar chart below ranks the 20 most-streamed songs globally. Click any bar to highlight
    that song's rank trajectory in the U.S. chart on the right. Use the mini-chart at the
    bottom to zoom into a specific time window.
    """
)
st.altair_chart(chart_vis1_top20_streams(top20_songs, us_data_20), use_container_width=True)
st.caption(
    "Takeaway: **Blinding Lights** leads the pack by a wide margin — but look at its rank "
    "trajectory. While most hits spike quickly then fade below the top 50, Blinding Lights "
    "maintained a near-top-10 position in the U.S. for well over a year. Total streams reward "
    "longevity just as much as peak popularity."
)

st.header("2) What the numbers obscure")
st.write(
    """
    The mean stream count (red dashed line) sits around 1.4 billion streams. Notice that most
    songs in the top 20 cluster near or below that threshold, while a few — Blinding Lights,
    Shape of You, Dance Monkey — pull far ahead. This concentration at the top is not random:
    it reflects algorithmic amplification, playlist placement, and the compounding effect of
    sustained chart presence. A song that stays in the top 50 for 18 months accumulates streams
    in ways that a two-week viral moment simply cannot match.
    """
)
st.write(
    """
    The rank trajectory chart makes this visible. Songs like *Someone You Loved* show a sharp
    initial rise followed by a steep drop — a classic viral arc. *Blinding Lights*, by contrast,
    exhibits multiple peaks and a remarkably slow decay, suggesting repeated cultural moments
    (sync placements, social media trends, algorithmic re-recommendations) kept it circulating
    long after its release.
    """
)

st.info(
    "In the next section, we drill deeper into **Blinding Lights** specifically — comparing its "
    "performance across regions and testing whether its longevity was consistent worldwide or "
    "driven by a handful of markets."
)

st.header("3) The decay curve: does every hit fade at the same rate?")
st.write(
    """
    To isolate what made *Blinding Lights* structurally different, we normalize each song's
    timeline by days since its U.S. chart debut — removing the distortion of different release
    dates and letting us compare decay curves directly. The five peer songs are the next
    highest-streamed titles globally; all were massive hits by any standard.
    """
)
st.altair_chart(chart_vis2_decay_curve(top20_songs, us_data_20), use_container_width=True)
st.caption(
    "Takeaway: Every peer song drops below rank 100 within roughly 200–400 days and never "
    "recovers. **Blinding Lights** (red) does dip — but repeatedly resurfaces near the top 50, "
    "sustaining chart presence for over 700 days. This is the fingerprint of a song that kept "
    "finding new audiences rather than simply exhausting its initial one."
)

st.write(
    """
    What drives that kind of resilience? The short answer is re-entry events: moments when a
    song re-enters cultural circulation long after its original release. For *Blinding Lights*,
    these included a viral TikTok fitness trend, prominent sync placements, and Spotify's own
    algorithmic re-recommendations triggered each time its streaming velocity picked up. The
    decay curve is the signature of a song that algorithmic and cultural forces kept pulling
    back to the surface — something its peers simply did not experience at the same scale.
    """
)

st.header("4) The re-entry fingerprint")
st.write(
    """
    The decay curve showed *Blinding Lights* recovering after dips. But how many times did that
    actually happen — and how does it compare to every other song in the top 20? The chart below
    makes it concrete. Each bar segment represents a distinct stretch where a song held a U.S.
    top-10 position; a gap of more than 14 days signals a true exit and re-entry rather than
    a brief fluctuation. The number at the end of each row is the total run count.
    """
)
st.altair_chart(chart_vis4_reentry(us_data_20), use_container_width=True)
st.caption(
    "Takeaway: Most songs have a single bar — one continuous top-10 run that ends and never returns. "
    "**Blinding Lights** sits at the top with more distinct runs than any other song in the top 20, "
    "and its segments are spread across a longer time window. This is the clearest evidence yet that "
    "BL's dominance was not a single event but a repeating cycle — driven by cultural re-entry "
    "moments that no other song in this dataset matched."
)
st.write(
    """
    This is what separates *Blinding Lights* from every other mega-hit of the streaming era. Raw
    stream counts can be accumulated by a two-week viral moment at massive scale. Chart longevity
    can be sustained by one very loyal fanbase. But repeatedly *re-entering* the top 10 after
    dropping out requires something rarer: a song that keeps finding new audiences, new contexts,
    and new reasons to be listened to — months and years after its release. That is the anatomy
    of a true streaming phenomenon.
    """
)

st.header("5) What actually makes a song popular? A data-driven answer")
st.write(
    """
    We've seen *Blinding Lights* dominate the charts — but *why*? To answer that, we ran a
    **multiple linear regression** on the top 500 most-streamed songs. Think of it like this:
    we gave a computer 7 musical ingredients (tempo, energy, danceability, and so on) and asked
    it, *"given just these numbers, how well can you predict how popular a song will be?"*

    To make the comparison fair, each feature was **standardized** — rescaled so that a "one
    unit" change means the same thing across all features. That way, the bar lengths below
    directly answer: *which ingredient matters most?* A longer bar means that feature has a
    stronger relationship with popularity, regardless of whether it pushes the song up or down.
    """
)
_, center_col, _ = st.columns([1, 3, 1])
with center_col:
    st.altair_chart(chart_feature_importance(top500_full), use_container_width=False)
st.caption(
    "**How to read this:** Each bar shows how strongly a musical feature is associated with "
    "a song's popularity score — the longer the bar, the more that feature matters. "
    "Because we standardized everything first, these bars are directly comparable to each other."
)
st.write(
    """
    **Key takeaways:**
    - **Acousticness** and **instrumentalness** tend to be the strongest predictors —
      highly acoustic or purely instrumental songs tend to score lower on popularity,
      suggesting that mainstream hits lean heavily on vocals and produced sound.
    - **Loudness** has a meaningful positive relationship with popularity: louder,
      more compressed tracks tend to perform better on streaming platforms.
    - **Tempo**, **danceability**, and **energy** sit in the middle — they matter, but
      they're not the dominant drivers on their own.
    - **Speechiness** and **valence** (how "happy" a song sounds) have the weakest
      relationships, suggesting that lyrical density and emotional tone are less
      predictive of chart success than raw sonic texture.

    Taken together, the model suggests that popular songs tend to be loud, produced
    (rather than acoustic), and vocally driven — a profile that *Blinding Lights* fits almost perfectly.
    """
)

st.header("6) The sonic fingerprint: where does Blinding Lights sit musically?")
st.write(
    """
    Chart performance tells us *how* a song behaved — but not *why*. One clue lies in its
    musical DNA. The ridge plots below show the distribution of seven audio features across
    the top 20 most-popular songs on Spotify. Each curve represents how that feature is spread
    across those songs; the vertical line marks exactly where *Blinding Lights* falls on each
    distribution. Tempo is highlighted separately because it stands out most clearly from the pack.
    """
)
col_ridge, col_dev = st.columns([3, 2], gap="large")
with col_ridge:
    st.altair_chart(chart_ridge_features(features_clean), use_container_width=False)
with col_dev:
    st.altair_chart(chart_bl_feature_deviation(features_clean), use_container_width=True)
st.caption(
    "Takeaway: *Blinding Lights* sits at the high end of tempo and energy relative to its peers "
    "(red bars = above the top-20 average), while landing near the middle on danceability and valence. "
    "Its tempo is the sharpest outlier — faster than virtually every other mega-hit, which may partly "
    "explain its staying power across workout playlists, dance trends, and sync placements."
)
