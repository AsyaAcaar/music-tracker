# 🎵 Music Tracker

A desktop app that recommends songs based on your mood. Pick how you feel, spin the wheel and discover a song from a library of 200 real Spotify tracks.

Built with **Python, Tkinter, Pandas and Matplotlib** as a Visual Programming term project.

![Discover tab](screenshots/discover.jpg)

## Features

| Tab | What it does |
|---|---|
| 🎰 **Discover** | Choose a mood (Happy, Calm, Intense, Sad or Any) and press **SPIN**. An animated wheel slows down and lands on a random song of that mood. |
| 🔍 **Search** | Search by song or artist (not case-sensitive) and filter by mood. Double-click a song to add it to favorites. |
| ❤️ **Favorites** | Your saved songs, colored by mood. Favorites are stored in `favorites.csv`, so they stay after the app is closed. |
| 📊 **Statistics** | Summary boxes, favorites-by-mood bar chart, a valence/energy “mood map” of the library and a **My Music Personality** card. |

## How the mood is calculated

Every song in the dataset has two Spotify audio features between 0 and 1:
**valence** (how positive it sounds) and **energy** (how intense it is).

| | Energy < 0.6 | Energy ≥ 0.6 |
|---|---|---|
| **Valence ≥ 0.5** | 😌 Calm | 😊 Happy |
| **Valence < 0.5** | 😢 Sad | 🔥 Intense |

## Getting started

Requires **Python 3.10+** with Tkinter (included in the standard installer from python.org).

```bash
git clone https://github.com/<your-username>/music-tracker.git
cd music-tracker
python3 -m pip install -r requirements.txt
python3 main.py
```

On Windows use `python` instead of `python3`.

## Project structure

```
music-tracker/
├── main.py            # Window, dark theme and the four tabs
├── data.py            # Shared module: file paths, colors, favorites functions
├── discover_tab.py    # Mood buttons, spinning wheel, result card
├── search_tab.py      # Search box, mood filter, results table
├── favorites_tab.py   # Favorites table, remove
├── stats_tab.py       # Summary boxes, charts, music personality window
├── veri_hazirla.py    # One-time data preparation: dataset.csv -> songs.csv
├── songs.csv          # The 200-song library used by the app
└── requirements.txt
```

## Data

Songs come from the [Spotify Tracks Dataset](https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset) by maharshipandya on Kaggle (BSD license).
`veri_hazirla.py` cleans the ~114,000-row dataset (removes empty rows and duplicates, keeps at most 3 songs per artist), calculates the mood of each song and selects the 45 most popular international and 5 most popular Turkish songs for each mood.

`songs.csv` is already included. To rebuild it, download `dataset.csv` from Kaggle, put it in the project folder and run:

```bash
python3 veri_hazirla.py
```

## Screenshots

| Search | Favorites |
|---|---|
| ![Search](screenshots/search.jpg) | ![Favorites](screenshots/favorites.jpg) |

| Statistics | My Music Personality |
|---|---|
| ![Statistics](screenshots/stats.jpg) | ![Personality](screenshots/personality.jpg) |

## Team

Developed by a two-person team as a Visual Programming term project (2026). See the repository's contributors for the team members.
