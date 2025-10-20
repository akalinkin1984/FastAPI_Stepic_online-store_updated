from fastapi import APIRouter, Depends, status, HTTPException
from typing import Annotated
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func

from app.db_depends import get_async_db
from app.schemas import AddReview, Review, User
from app.models.products import Product
from app.models.reviews import Review as ReviewModel
from app.auth import get_current_buyer, get_current_admin


router = APIRouter(prefix='/reviews', tags=['reviews'])


@router.get('/', response_model=list[Review])
async def all_reviews(db: Annotated[AsyncSession, Depends(get_async_db)]):
    """
    Получение всех отзывов.
    """
    reviews = await db.scalars(select(ReviewModel).where(ReviewModel.is_active == True))

    return reviews.all()


@router.get('/products/{product_id}/reviews/', response_model=list[Review])
async def products_reviews(db: Annotated[AsyncSession, Depends(get_async_db)], product_id: int):
    """
    Получение отзывов о конкретном товаре
    """
    product = await db.scalar(select(Product).where(Product.id == product_id, Product.is_active == True))
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Product not found'
        )

    reviews = await db.scalars(select(ReviewModel).where(ReviewModel.product_id == product.id, ReviewModel.is_active == True))

    if not reviews:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='There are no reviews'
        )
    return reviews.all()


@router.post('/', response_model=Review)
async def add_review(db: Annotated[AsyncSession, Depends(get_async_db)],
                         add_review: AddReview,
                         current_user: User = Depends(get_current_buyer)):
    """
    Добавление отзыва, только пользователей с ролью buyer
    """
    product = await db.scalar(select(Product).where(Product.id == add_review.product_id))
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='There is no product found'
        )

    db_review = ReviewModel(**add_review.model_dump(), user_id=current_user.id)

    avg_rating = await db.execute(select(func.avg(ReviewModel.grade)).where(
        ReviewModel.product_id == product.id,
        ReviewModel.is_active == True))

    product.rating = avg_rating.scalar() or 0.0

    db.add(db_review)
    await db.commit()
    await db.refresh(db_review)

    return db_review


@router.delete('/{review_id}')
async def delete_reviews(db: Annotated[AsyncSession, Depends(get_async_db)], review_id: int,
                         current_user: User = Depends(get_current_admin)):
    """
    Мягкое удаление отзыва, только для пользователей с ролью "admin"
    """

    review = await db.scalar(select(ReviewModel).where(ReviewModel.id == review_id, ReviewModel.is_active == True))
    if review is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='There is no review found'
        )

    review.is_active = False

    product = await db.scalar(select(Product).where(Product.id == review.product_id))

    avg_rating = await db.execute(select(func.avg(ReviewModel.grade)).where(
        ReviewModel.id != review_id,
        ReviewModel.product_id == product.id,
        ReviewModel.is_active == True))

    product.rating = avg_rating.scalar() or 0.0

    await db.commit()

    return {"message": "Review deleted"}
