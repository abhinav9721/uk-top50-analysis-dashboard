---
title: "UK Top 50 Playlist: Market Structure, Artist Diversity & Content Localisation"
subtitle: "Research paper prepared for Atlantic Recording Corporation management"
date: "Data window: 18 May 2024 - 27 Nov 2025"
---

# Abstract

This paper analyses 555 daily snapshots of the UK Top 50 playlist (27,750 playlist slots, 838 distinct songs, 356 credited artists) to describe how the UK market is structured: who dominates, how much of the chart is domestic, how collaborations, explicit content, release format and track length relate to chart presence. Four results matter most for strategy. **(1)** The chart is open at the artist level (Herfindahl index 116; about 48 different artists on an average day) but is headed by a few international catalogue acts, led by Taylor Swift at 6.1% of all artist credits. **(2)** UK artists' share of classified slots fell from about 45% in Q2 2024 to about 15% in Q4 2025, and UK artists are under-represented in the Top 10 (19%) compared with positions 26-50 (28%). **(3)** Singles hold 54% of Top-10 slots against 32% of positions 26-50, and each single stays on the chart about twice as long as an album track (53.8 vs 25.0 days). **(4)** Explicit tracks are 32% of slots, concentrate towards the top (40% of the Top 10), but individual explicit songs have shorter chart lives than clean ones (25.7 vs 38.3 days). The December 2024 chart was dominated by seasonal catalogue (57% of slots), which distorts any monthly comparison.

# 1. Background and objectives

The UK is globally influential but culturally distinct, and the commercial question for Atlantic Recording Corporation is where UK strategy should differ from a US-derived playbook. This study turns the daily UK Top 50 data into structural and cultural indicators that support four decisions: artist signing, UK-specific marketing, release-format optimisation and cross-border promotion. The brief set five questions:

1. How is artist dominance distributed?
2. Does the chart favour domestic or international artists?
3. How do collaborations influence chart presence?
4. Does explicit content perform differently?
5. How does album structure (single vs album size) affect success?

Section 6 states clearly which of these the data can and cannot answer.

# 2. Data and method

**Source.** `Atlantic_United_Kingdom.csv`: one row per date x position with song, artist credit, popularity score, duration, album type, album track count, explicit flag and artwork URL.

**Validation (phase 2-3).** All 27,800 raw rows parsed. One date (1 March 2025) contained two complete snapshots (100 rows); the later snapshot, which agrees better with the neighbouring days, was kept (50 rows removed). Four calendar days are missing (14 Mar, 25 Mar, 11 Jul, 13 Aug 2025). After cleaning every one of the 555 days has exactly 50 entries (27,750 slots). A popularity score of 0 occurs in 136 rows and is treated as missing. Five 'Various Artists' rows are kept as tracks but excluded from artist metrics.

**Artist normalisation.** Collaborations are split on " & " as specified. Five acts whose names contain "&" or "," (Chase & Status; Earth, Wind & Fire; Tyler, The Creator; Baddiel, Skinner & Lightning Seeds; Richy Mitch & The Coal Miners) are protected from splitting, descriptor tokens such as "sped up + slowed" are dropped, and spelling variants are merged (e.g. Charli xcx / Charli XCX). An *appearance* is one artist credited on one slot; a collaboration credits every artist on it.

**Domestic vs international.** The dataset has no nationality field, so a reference table of artist home countries (`data/reference/artist_country.csv`) was compiled manually for all 356 artists: 325 are mapped (13 at medium confidence) and 31 are unknown. A slot is *Domestic* if every credited artist is from the UK, *International* if none is, and *Mixed* otherwise. Slots with any unknown artist are *Unclassified* (4.4% of slots) and excluded from origin shares. The table is editable and the whole analysis re-runs from it.

**KPIs.**

| KPI | Definition |
|---|---|
| Artist Concentration Index | Herfindahl-Hirschman Index of artist shares of appearances, x 10,000 |
| Unique Artist Count | Distinct artists in the selection |
| Collaboration Ratio | Share of slots with 2+ credited artists |
| Explicit Content Share | Share of slots flagged explicit |
| Single vs Album Ratio | Single slots / (album + compilation slots) |
| Content Variety Index | Mean normalised Shannon entropy of artist, release format, explicitness, duration bucket and collaboration type (0-1) |

Supporting measures: CR5/CR10 (share of the 5/10 largest artists), Gini coefficient of appearances, diversity score (mean daily unique artists / credits) and daily new-entry rate.

# 3. Findings

## 3.1 Market structure and artist dominance

The playlist is **broad at the artist level but top-heavy in its leaders**. Across the window 356 artists appear, and on an average day 48.5 different artists share the 50 slots (8.9 different artists in the Top 10). The period-level Herfindahl index is 116 (out of 10,000), i.e. very unconcentrated, and the average *daily* index is 387 (a perfectly even 50-artist day would score 200).

Dominance is nevertheless unequal (Gini 0.68). Taylor Swift alone holds 2,091 slots (6.1% of credits, 499 of 555 days, 86 different songs). The five largest artists (Taylor Swift, Sabrina Carpenter, Billie Eilish, Olivia Rodrigo, Chappell Roan) hold 15.3% of credits and the ten largest 22.8%. Without Taylor Swift the index falls from 116 to 90. The average day's five largest artists account for 26.9% of that day's credits. The best-represented UK acts are Central Cee (1.5%), Dua Lipa (1.4%) and Chase & Status (1.4%).

![Top 15 artists by share of artist credits.](figures/fig1_top_artists.png){ width=85% }

![Lorenz curve of artist presence.](figures/fig2_lorenz.png){ width=60% }

**Implication.** No artist or label can lock the chart, and 356 artists in 18 months confirms room for new entrants. The practical competitive set at the top is a small group of global pop and catalogue acts.

## 3.2 Domestic vs international

Of slots whose origin is known (95.6%), **25.6% are Domestic UK, 69.9% International and 4.5% Mixed** (UK x international collaborations). Counting each artist credit, 51.5% are US artists and 33.1% UK, followed by Canada (4.6%), Australia (2.9%), Germany (1.7%), South Korea (1.1%) and Ireland (1.1%).

Two patterns stand out:

* **Domestic share has fallen sharply.** UK artists held 45.1% of classified slots in Q2 2024 (a partial quarter starting 18 May), 29.2% in Q4 2024, 14.8% in Q2 2025 and 14.5% in Q4 2025 (to 27 Nov). The trend is large enough to survive plausible mapping errors, but the window is only 18 months and may reflect the specific release calendar.
* **UK artists are stronger lower down.** Domestic share is 19.2% in the Top 10, 26.0% in positions 11-25 and 28.0% in 26-50.

International slots also carry a higher average popularity score (88.7 vs 84.2 for domestic), a higher explicit share (36.7% vs 20.2%) and a lower single share (29.2% vs 47.3%). UK entries are therefore more often single-led and cleaner, while international entries are more album- and explicit-heavy.

![Domestic vs international mix by month.](figures/fig3_origin_trend.png){ width=85% }

![Origin mix by rank group.](figures/fig4_origin_by_rank.png){ width=60% }

## 3.3 Collaboration structure

**17.7% of slots (16.3% of distinct songs) are collaborations**, with 2.35 artists on an average collaboration (maximum 3). Collaboration frequency is 18.4% in the Top 10, 20.0% in positions 11-25 and 16.1% in 26-50, so collaborations are slightly more common in the upper half of the chart than in the lower half, but the gap is modest.

Collaboration is much stickier for UK acts than the song count suggests. Among domestic slots 23.0% are collaborations, against only 11.8% of domestic *songs*; for international acts the figures are 7.5% of slots and 12.1% of songs. UK collaborations such as *Prada* (cassö x RAYE x D-Block Europe, 348 days) and *Sprinter* (Dave x Central Cee, 285 days) stay on the chart far longer than international collaborations. Explicit tracks are collaborations more often than clean ones (24.7% vs 14.5% of slots).

The collaboration network has 158 artists, 141 links and 43 separate clusters; the largest cluster has only 19 artists. Most connected are The Weeknd (7 partners), Central Cee (6), Chase & Status (6), Jung Kook (5) and Sonny Fodera (5). The strongest single partnership is Kanye West and Ty Dolla $ign (26 shared songs); the longest-running UK pairing is Central Cee and Dave (4 songs, 391 slot-days). The network is a set of small, project-based islands rather than one connected scene.

![Collaboration frequency by rank group.](figures/fig5_collab_rank.png){ width=55% }

![Collaboration network (clusters of 3 or more artists).](figures/fig6_network.png){ width=95% }

## 3.4 Explicit content

**32.0% of slots are explicit** (40.9% of distinct songs). Explicit share rises towards the top: 40.4% in the Top 10, 33.2% in positions 11-25 and 28.0% in 26-50. Explicit slots sit on average at position 23.5 vs 26.5 for clean slots. However, explicit songs spend fewer days on the playlist (mean 25.7 vs 38.3 days, median 6 vs 9), which is why explicit songs are a larger share of songs than of slots.

Explicit share varies strongly with the calendar: 15.0% in December 2024, against 26-44% in other months (peak 43.6% in February 2025), because Christmas catalogue crowds out new releases. Explicit share is also higher among extended (>4:30) tracks (52.7%) and short tracks (<2:30, 42.6%) than standard-length tracks (25.8%).

*What this does and does not show.* The data show that explicit content is a mainstream, upper-chart feature of the UK playlist. They cannot show that UK listeners are more or less sensitive than US listeners, because no US comparison is in the dataset. Clean versions remain relevant for UK radio and retail environments, which the playlist data do not measure.

![Explicit share by rank group and by position.](figures/fig7_explicit.png){ width=95% }

## 3.5 Album structure and release format

Singles account for **39.8% of slots but 28.8% of distinct songs** (241 singles, 589 album tracks, 8 compilation tracks), a single : album slot ratio of 0.66. Singles are also much closer to the top: 54.0% of Top-10 slots are singles, 43.6% of positions 11-25 and 31.7% of 26-50. Each single stays on the playlist for 53.8 days on average (median 21) against 25.0 days (median 5) for an album track.

Parent-release size shows a clear gradient. Slots from one-track releases average position 21.5 and 29% of them are in the Top 10; 13-20 track albums average position 28.0 (15% in the Top 10); releases with 21 or more tracks (deluxe editions and back-catalogue albums) average position 30.0, only 9% Top 10 and the lowest popularity (83.1). The median parent release has 12 tracks. 1,702 slots are labelled 'single' by the source although the release has more than one track (EP-style singles); they are retained as singles.

![Release format and parent-release size.](figures/fig8_format.png){ width=95% }

## 3.6 Track duration

The average track is 3.29 minutes (median 3.11). Standard-length tracks (2:30-3:30) are 46.9% of slots, long tracks (3:30-4:30) 32.5%, short-form tracks (<2:30) 14.5% and extended tracks (>4:30) only 6.1%. Extended tracks sit lower (average position 29.9, 8.7% Top-10 share) than short, standard or long ones (average positions 25-26, 19-23% Top-10 share). Across all tracks, duration is almost unrelated to rank (Spearman 0.06); popularity score is moderately related (Spearman -0.33, higher popularity at better positions).

![Track duration distribution and buckets.](figures/fig9_duration.png){ width=95% }

## 3.7 Churn and seasonality

The playlist moves slowly: on an average day only 7.3% of entries (about 3.7 songs) were not in the previous day's list. *Mr. Brightside* appears on 511 of 555 days, *Cruel Summer* on 496, *Stick Season* on 408. In December 2024, Christmas and Halloween-type catalogue (identified by title keywords, an approximation) filled 57% of slots, against about 15% in November 2024. Any quarter-on-quarter comparison that includes a December should be read with this in mind.

![Daily Top-5 concentration (weekly average).](figures/fig10_concentration.png){ width=75% }

# 4. KPI summary (full window)

| KPI | Value |
|---|---|
| Artist Concentration Index (HHI) | 116 (average daily HHI 387) |
| Unique Artist Count | 356 (48.5 per day) |
| Collaboration Ratio | 17.7% of slots |
| Explicit Content Share | 32.0% of slots |
| Single vs Album Ratio | 0.66 (singles = 39.8% of slots) |
| Content Variety Index | 0.78 |
| Top-1 / Top-5 / Top-10 artist share | 6.1% / 15.3% / 22.8% |
| Gini of artist presence | 0.68 |
| Domestic / International / Mixed (classified slots) | 25.6% / 69.9% / 4.5% |
| Mean / median duration | 3.29 / 3.11 min |

Content Variety components: explicitness 0.90, artist 0.85, duration 0.84, collaboration 0.67, release format 0.63. Release format is therefore the least varied dimension of the playlist (singles vs albums are far from evenly balanced), and explicitness the most balanced.

# 5. Recommendations

1. **Signing: prioritise UK acts that can win the upper chart, not just the chart.** UK artists are present across the playlist but are under-represented in the Top 10 (19% vs 28% in 26-50) and their share has declined through the window. The low concentration level means a newly signed act can reach the chart; the evidence supports investing where UK acts are already strongest (single-led, collaboration-friendly releases) and benchmarking against the best-represented UK acts (Central Cee, Dua Lipa, Chase & Status).
2. **Marketing: lead with singles.** Singles hold more than half the Top-10 slots and last about twice as long per song. For album campaigns, plan a lead-single window and sustain individual album tracks rather than relying on the album as a unit; very large deluxe/catalogue releases rarely reach the Top 10.
3. **Collaboration: make it a planned lever for UK artists.** UK collaborations stay on the chart longer relative to their number. Partnerships between UK acts, and UK x international pairings, deserve a structured A&R pipeline; the network shows many isolated pairs but few bridging artists, so bridging acts (The Weeknd, Central Cee, Chase & Status) are natural partners.
4. **Explicit content: deliver clean and explicit versions and time releases.** A third of slots (40% of the Top 10) are explicit, so explicit content does not hold a track back in the UK. Explicit tracks have shorter chart lives, which argues for longer-tail support of explicit releases and always shipping a clean edit for radio and retail. Avoid judging explicit performance from December data.
5. **Format: no need to optimise duration per se.** Duration is nearly unrelated to rank; the only clear signal is that tracks over 4:30 sit lower. Shorter radio edits of long tracks are a low-risk option.
6. **Calendar: plan around Q4.** Seasonal catalogue occupies more than half of the December playlist; new releases competing in December need to be scheduled with that in mind.
7. **Cross-border promotion.** International acts supply 70% of classified slots; for Atlantic's international roster the UK market is open (no dominant gatekeeper), whereas for UK acts the chart is increasingly contested by international acts.

# 6. Limitations

* **No US benchmark.** The dataset contains only UK data, so claims that the UK differs from the US (explicit sensitivity, album vs single behaviour) are not tested here. Adding the US Top 50 would answer them directly.
* **No stream counts.** Playlist position and a 0-100 popularity score are proxies for consumption; popularity is a snapshot measure and has gaps (136 zero values).
* **Manual origin mapping.** Artist countries come from the analyst's knowledge, not an authoritative source. 31 artists are unknown (4.4% of slots) and 13 mappings are medium confidence; correct `data/reference/artist_country.csv` and re-run to update all figures.
* **Collaboration detection** relies on the " & " delimiter in the artist field; featured artists listed only in the song title would not be detected.
* **Observation dependence.** The same song appears on many days, so slot-level percentages describe presence, not independent samples; formal significance tests are deliberately not reported.
* **Single, short window.** The window contains one December and 18 months; seasonal and trend statements are therefore indicative.
* **Release format** uses the source's `album_type`; EP-style singles are counted as singles.

# 7. Conclusion

The UK Top 50 is a structurally open but increasingly international market: broad in artist count, led by a few global catalogue and pop acts, with a falling UK share, single-led upper ranks, widespread but not decisive explicit content and slow turnover. The dashboard accompanying this paper (`app.py`) lets management slice every statistic by date, artist, origin, album type, explicit flag, solo/collaboration and rank cut-off, and the pipeline (`scripts/run_pipeline.py`) regenerates all tables and figures when new data are added.

# Appendix A. Data quality log

* Raw rows 27,800; clean rows 27,750; 555 of 559 calendar days present.
* Duplicate snapshot: 1 March 2025 (100 rows; 50 removed).
* Missing days: 2025-03-14, 2025-03-25, 2025-07-11, 2025-08-13.
* Popularity = 0: 136 rows (treated as missing).
* 'Various Artists': 5 rows (kept for track-level analysis, excluded from artist metrics).
* Slots labelled 'single' on releases with more than one track: 1,702.

# Appendix B. Reproducing the analysis

```
pip install -r requirements.txt
python scripts/run_pipeline.py     # cleaned data, KPI JSON, tables, figures
streamlit run app.py               # interactive dashboard
```
