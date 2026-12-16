from fastapi import APIRouter, Depends, Response, status

from app.core.depends import get_movie_service
from app.schemas.movie import MovieCreate, MovieResponse, MovieUpdate
from app.services.movie import MovieService

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("", response_model=list[MovieResponse])
async def get_movies(service: MovieService = Depends(get_movie_service)):
    return await service.get_movies()


@router.get("/{movie_id}", response_model=MovieResponse)
async def get_movie(movie_id: int, service: MovieService = Depends(get_movie_service)):
    return await service.get_movie(movie_id)


@router.post("", response_model=MovieResponse, status_code=status.HTTP_201_CREATED)
async def create_movie(
    data: MovieCreate,
    service: MovieService = Depends(get_movie_service),
):
    return await service.create_movie(data)


@router.put("/{movie_id}", response_model=MovieResponse)
async def update_movie(
    movie_id: int,
    data: MovieUpdate,
    service: MovieService = Depends(get_movie_service),
):
    return await service.update_movie(movie_id, data)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_movie(
    movie_id: int,
    service: MovieService = Depends(get_movie_service),
):
    await service.delete_movie(movie_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
