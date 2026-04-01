# tests/test_movies.py

def test_get_movies(client):
    response = client.get("/movies")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    if data:
        movie = data[0]
        assert "id" in movie
        assert "title" in movie
        assert "genre" in movie
        assert "rating" in movie
        assert "rating_avg" in movie

def test_get_movie_details(client):
    response = client.get("/movies/1")
    # Puede que no exista película con id 1
    assert response.status_code in (200, 404)
    if response.status_code == 200:
        movie = response.json()
        assert movie["id"] == 1
        assert "title" in movie
        assert "rating" in movie