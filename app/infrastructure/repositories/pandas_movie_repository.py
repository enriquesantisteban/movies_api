from app.domain.ports.movie_repository import MovieRepository
from app.domain.models.movie import Movie
from app.data.movies_loader import df_movies


class PandasMovieRepository(MovieRepository):

    def get_paginated(self, page: int, per_page: int):
        start = (page - 1) * per_page
        end = start + per_page

        data = df_movies.iloc[start:end].to_dict(orient="records")

        return [
            Movie(
                id=row["id"],
                title=row["title"],
                genre=row.get("genre_clean", ""),
                overview=row["overview"]
            )
            for row in data
        ]