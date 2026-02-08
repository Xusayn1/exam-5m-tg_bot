from aiogram import Router

from . import start
from . import courses


def include_routers():
    main_router = Router()
    main_router.include_router(start.router)
    main_router.include_router(courses.router)

    return main_router
