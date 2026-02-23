import logging

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from bot.config import settings
from bot.db import init_db
from bot.handlers.admin import router as admin_router
from bot.webhooks.tribute import handle_tribute_webhook
from bot.webhooks.oxapay import handle_oxapay_webhook

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def on_startup(app: web.Application) -> None:
    bot: Bot = app["bot"]

    await init_db()

    # Set TG bot webhook
    await bot.set_webhook(
        url=settings.webhook_url,
        drop_pending_updates=True,
    )
    logger.info("Telegram webhook set: %s", settings.webhook_url)


async def on_shutdown(app: web.Application) -> None:
    bot: Bot = app["bot"]

    # Delete TG webhook
    await bot.delete_webhook()
    logger.info("Telegram webhook deleted")

    # Close bot session
    await bot.session.close()


def main() -> None:
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode="HTML"),
    )

    dp = Dispatcher()
    dp.include_router(admin_router)

    app = web.Application()
    app["bot"] = bot

    # Setup aiogram webhook handler
    webhook_handler = SimpleRequestHandler(dispatcher=dp, bot=bot)
    webhook_handler.register(app, path=settings.webhook_path)

    # Health check
    async def health(request: web.Request) -> web.Response:
        return web.Response(text="OK")

    app.router.add_get("/health", health)

    # Setup Tribute webhook
    app.router.add_post(settings.tribute_webhook_path, handle_tribute_webhook)

    # Setup OxaPay webhook
    app.router.add_post(settings.oxapay_webhook_path, handle_oxapay_webhook)

    # Lifecycle hooks
    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)

    setup_application(app, dp, bot=bot)

    logger.info("Starting bot on port %d", settings.webhook_port)
    web.run_app(
        app,
        host="0.0.0.0",
        port=settings.webhook_port,
    )


if __name__ == "__main__":
    main()
