import io
import os
import textwrap
import tkinter as tk
from tkinter import ttk, messagebox

import numpy as np
import requests
from PIL import Image, ImageTk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


OMDB_API_KEY = os.environ.get("OMDB_API_KEY")

if not OMDB_API_KEY:
    OMDB_API_KEY = "<YOUR OMDB API KEY HERE>"  # fallback for local use
    
OMDB_URL = "http://www.omdbapi.com/"


class MovieEmbeddingApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Movie Embeddings Demo")
        self.root.geometry("1400x850")

        self.current_movie_title = None
        self.current_poster_image_pil = None
        self.current_poster_image_tk = None

        self.embedded_movies = []

        self._build_ui()
        self._build_plot()

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill="both", expand=True)

        controls = ttk.Frame(main)
        controls.pack(side="left", fill="y", padx=(0, 12))

        plot_frame = ttk.Frame(main)
        plot_frame.pack(side="right", fill="both", expand=True)

        self.plot_frame = plot_frame

        title_label = ttk.Label(
            controls,
            text="Movie Embeddings Demo",
            font=("Arial", 16, "bold")
        )
        title_label.pack(anchor="w", pady=(0, 10))

        desc = (
            "Type a movie title, fetch its poster, set 3 embedding coordinates, "
            "and place the poster in a 3D space."
        )
        ttk.Label(
            controls,
            text=textwrap.fill(desc, width=38),
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        ttk.Label(controls, text="Movie title:").pack(anchor="w")
        title_row = ttk.Frame(controls)
        title_row.pack(fill="x", pady=(4, 12))

        self.movie_entry = ttk.Entry(title_row, width=30)
        self.movie_entry.pack(side="left", fill="x", expand=True)
        self.movie_entry.bind("<Return>", lambda event: self.fetch_movie())

        ttk.Button(
            title_row,
            text="Fetch Poster",
            command=self.fetch_movie
        ).pack(side="left", padx=(8, 0))

        self.poster_preview_label = ttk.Label(
            controls,
            text="No poster loaded",
            relief="solid",
            anchor="center",
            width=28
        )
        self.poster_preview_label.pack(pady=(0, 12))

        self.movie_info_label = ttk.Label(
            controls,
            text="",
            justify="left",
            wraplength=280
        )
        self.movie_info_label.pack(anchor="w", pady=(0, 12))

        self.cost_var = tk.DoubleVar(value=0.0)
        self.humor_var = tk.DoubleVar(value=0.0)
        self.maturity_var = tk.DoubleVar(value=0.0)

        self._make_slider(
            parent=controls,
            label="Cost",
            variable=self.cost_var,
            left_text="Low budget",
            right_text="Blockbuster"
        )

        self._make_slider(
            parent=controls,
            label="Humor",
            variable=self.humor_var,
            left_text="Serious",
            right_text="Hilarious"
        )

        self._make_slider(
            parent=controls,
            label="Audience maturity",
            variable=self.maturity_var,
            left_text="Kids",
            right_text="18+"
        )

        button_row = ttk.Frame(controls)
        button_row.pack(fill="x", pady=(16, 8))

        ttk.Button(
            button_row,
            text="Embed",
            command=self.embed_current_movie
        ).pack(side="left", fill="x", expand=True)

        ttk.Button(
            button_row,
            text="Clear All",
            command=self.clear_all
        ).pack(side="left", fill="x", expand=True, padx=(8, 0))

        explanation = (
            "Axes:\n"
            "X = Cost\n"
            "Y = Humor\n"
            "Z = Audience maturity\n\n"
            "Range on every axis: -1.0 to 1.0"
        )
        ttk.Label(
            controls,
            text=explanation,
            justify="left"
        ).pack(anchor="w", pady=(12, 0))

    def _make_slider(
        self,
        parent: ttk.Frame,
        label: str,
        variable: tk.DoubleVar,
        left_text: str,
        right_text: str
    ) -> None:
        frame = ttk.LabelFrame(parent, text=label, padding=8)
        frame.pack(fill="x", pady=(0, 10))

        scale = tk.Scale(
            frame,
            from_=-1.0,
            to=1.0,
            resolution=0.01,
            orient="horizontal",
            variable=variable,
            length=260
        )
        scale.pack()

        labels = ttk.Frame(frame)
        labels.pack(fill="x")
        ttk.Label(labels, text=left_text).pack(side="left")
        ttk.Label(labels, text=right_text).pack(side="right")

    def _build_plot(self) -> None:
        self.fig = Figure(figsize=(9, 7), dpi=100)
        self.ax = self.fig.add_subplot(111, projection="3d")

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self._redraw_plot()

    def fetch_movie(self) -> None:
        if not OMDB_API_KEY:
            messagebox.showerror(
                "Missing API key",
                "Set the OMDB_API_KEY environment variable first."
            )
            return

        title = self.movie_entry.get().strip()
        if not title:
            messagebox.showwarning("Missing title", "Please enter a movie title.")
            return

        params = {
            "apikey": OMDB_API_KEY,
            "t": title
        }

        try:
            response = requests.get(OMDB_URL, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
        except Exception as exc:
            messagebox.showerror("API error", f"Could not fetch movie data.\n\n{exc}")
            return

        if data.get("Response") != "True":
            messagebox.showerror(
                "Movie not found",
                data.get("Error", "Unknown error while looking up the movie.")
            )
            return

        poster_url = data.get("Poster")
        if not poster_url or poster_url == "N/A":
            messagebox.showerror("No poster", "This movie does not have a poster available.")
            return

        try:
            image_response = requests.get(poster_url, timeout=20)
            image_response.raise_for_status()
            image_bytes = io.BytesIO(image_response.content)
            pil_image = Image.open(image_bytes).convert("RGBA")
        except Exception as exc:
            messagebox.showerror("Image error", f"Could not load poster image.\n\n{exc}")
            return

        self.current_movie_title = data.get("Title", title)
        self.current_poster_image_pil = pil_image

        preview = pil_image.copy()
        preview.thumbnail((250, 360))
        self.current_poster_image_tk = ImageTk.PhotoImage(preview)

        self.poster_preview_label.configure(
            image=self.current_poster_image_tk,
            text=""
        )

        info = (
            f"Title: {data.get('Title', 'Unknown')}\n"
            f"Year: {data.get('Year', 'Unknown')}\n"
            f"Genre: {data.get('Genre', 'Unknown')}\n"
            f"Rated: {data.get('Rated', 'Unknown')}"
        )
        self.movie_info_label.configure(text=info)

    def embed_current_movie(self) -> None:
        if self.current_poster_image_pil is None or self.current_movie_title is None:
            messagebox.showwarning(
                "No movie loaded",
                "Fetch a movie poster first."
            )
            return

        movie_record = {
            "title": self.current_movie_title,
            "x": float(self.cost_var.get()),
            "y": float(self.humor_var.get()),
            "z": float(self.maturity_var.get()),
            "image": self.current_poster_image_pil.copy()
        }
        self.embedded_movies.append(movie_record)
        self._redraw_plot()

    def clear_all(self) -> None:
        self.embedded_movies.clear()
        self._redraw_plot()

    def _redraw_plot(self) -> None:
        self.ax.clear()

        self.ax.set_title("3D Movie Embedding Space", pad=18)
        self.ax.set_xlabel("Cost")
        self.ax.set_ylabel("Humor")
        self.ax.set_zlabel("Audience maturity")

        self.ax.set_xlim(-1, 1)
        self.ax.set_ylim(-1, 1)
        self.ax.set_zlim(-1, 1)

        ticks = np.linspace(-1, 1, 5)
        self.ax.set_xticks(ticks)
        self.ax.set_yticks(ticks)
        self.ax.set_zticks(ticks)

        self._draw_axis_guides()

        for movie in self.embedded_movies:
            self._draw_movie_poster_in_3d(
                x=movie["x"],
                y=movie["y"],
                z=movie["z"],
                image=movie["image"],
                title=movie["title"]
            )

        self.canvas.draw()

    def _draw_axis_guides(self) -> None:
        # Central axis lines
        self.ax.plot([-1, 1], [0, 0], [0, 0], linewidth=1)
        self.ax.plot([0, 0], [-1, 1], [0, 0], linewidth=1)
        self.ax.plot([0, 0], [0, 0], [-1, 1], linewidth=1)

        # Light reference cube corners
        corners = np.array([
            [-1, -1, -1], [-1, -1,  1], [-1,  1, -1], [-1,  1,  1],
            [ 1, -1, -1], [ 1, -1,  1], [ 1,  1, -1], [ 1,  1,  1]
        ])
        self.ax.scatter(corners[:, 0], corners[:, 1], corners[:, 2], s=5, alpha=0.2)

    def _draw_movie_poster_in_3d(
        self,
        x: float,
        y: float,
        z: float,
        image: Image.Image,
        title: str
    ) -> None:
        img = image.copy()

        max_size = (90, 135)
        img.thumbnail(max_size, Image.LANCZOS)
        img_arr = np.asarray(img).astype(np.float32) / 255.0

        height_px, width_px = img_arr.shape[:2]

        poster_width = 0.22
        poster_height = poster_width * (height_px / width_px)

        # Poster is shown as a vertical rectangle in the Y-Z plane at x
        yy = np.linspace(y - poster_width / 2, y + poster_width / 2, width_px)
        zz = np.linspace(z - poster_height / 2, z + poster_height / 2, height_px)
        Y, Z = np.meshgrid(yy, zz)
        X = np.full_like(Y, x)

        self.ax.plot_surface(
            X,
            Y,
            Z,
            rstride=1,
            cstride=1,
            facecolors=img_arr,
            shade=False
        )

        self.ax.scatter([x], [y], [z], s=18)

        short_title = title if len(title) <= 22 else title[:19] + "..."
        self.ax.text(
            x,
            y,
            z - poster_height / 2 - 0.06,
            short_title,
            fontsize=8,
            ha="center"
        )


def main() -> None:
    root = tk.Tk()
    app = MovieEmbeddingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
