# Movie Embeddings Demo

A Tkinter desktop app that fetches a movie poster from OMDb, lets you set
"Cost", "Humor", and "Audience maturity" embedding values with sliders, and
plots the poster as a textured surface in a 3D embedding space.

## Prerequisites

- Python 3.10
- The `python3-tk` and `python3-venv` system packages (Tkinter is not
  installable via pip):

  ```bash
  sudo apt install python3-tk python3-venv
  ```

## Setup

The system has multiple conflicting matplotlib installations, which makes the
3D plot ("`Unknown projection '3d'`") crash if you run the script with the
system/user Python. Use an isolated virtual environment instead:

```bash
cd /home/vikram/Work/HHS/ITD-Pro/embeddings
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` pins known-good versions:

| Package    | Version |
|------------|---------|
| numpy      | 2.2.6   |
| requests   | 2.34.2  |
| Pillow     | 12.2.0  |
| matplotlib | 3.10.9  |

## Running

```bash
cd /home/vikram/Work/HHS/ITD-Pro/embeddings
source .venv/bin/activate
python movie_embeddings_demo.py
```

A window titled "Movie Embeddings Demo" opens with the 3D plot on the right
and controls (movie title entry, sliders, Embed/Clear buttons) on the left.

## OMDb API key

Fetching posters requires an OMDb API key. Set it via the `OMDB_API_KEY`
environment variable before running:

```bash
export OMDB_API_KEY=your_key_here
python movie_embeddings_demo.py
```

If `OMDB_API_KEY` is not set, `movie_embeddings_demo.py` falls back to a
hardcoded key, while `movie_embeddings_demo_NOKEY.py` falls back to a
placeholder string and will not work until you set the environment variable
to a real key.

## Deactivating

```bash
deactivate
```
