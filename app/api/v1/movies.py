from fastapi import APIRouter, Depends, Query, Response, status

from app.core.depends import get_current_user, get_movie_service
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.movie import MovieCreate, MovieResponse, MovieUpdate
from app.services.movie import MovieService

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("", response_model=PaginatedResponse[MovieResponse])
async def get_movies(
    genre: str | None = None,
    release_year: int | None = Query(default=None, ge=1888, le=2100),
    min_rating: float | None = Query(default=None, ge=0, le=10),
    search: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: MovieService = Depends(get_movie_service),
):
    return await service.get_movies(
        genre=genre,
        release_year=release_year,
        min_rating=min_rating,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.get("/{movie_id}", response_model=MovieResponse)
async def get_movie(movie_id: int, service: MovieService = Depends(get_movie_service)):
    return await service.get_movie(movie_id)


@router.post("", response_model=MovieResponse, status_code=status.HTTP_201_CREATED)
async def create_movie(
    data: MovieCreate,
    _: User = Depends(get_current_user),
    service: MovieService = Depends(get_movie_service),
):
    return await service.create_movie(data)


@router.put("/{movie_id}", response_model=MovieResponse)
async def update_movie(
    movie_id: int,
    data: MovieUpdate,
    _: User = Depends(get_current_user),
    service: MovieService = Depends(get_movie_service),
):
    return await service.update_movie(movie_id, data)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_movie(
    movie_id: int,
    _: User = Depends(get_current_user),
    service: MovieService = Depends(get_movie_service),
):
    await service.delete_movie(movie_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
