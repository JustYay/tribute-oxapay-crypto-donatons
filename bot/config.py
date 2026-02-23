from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    bot_token: str
    admin_id: int
    channel_id: int
    donations_topic_id: int

    tribute_api_key: str
    tribute_donate_url: str = ""

    oxapay_donate_url: str = ""

    webhook_host: str
    webhook_port: int = 3020
    webhook_path: str = "/webhook/telegram"
    tribute_webhook_path: str = "/webhook/tribute"
    oxapay_webhook_path: str = "/webhook/oxapay"

    @property
    def webhook_url(self) -> str:
        return f"{self.webhook_host}{self.webhook_path}"

    @property
    def tribute_webhook_url(self) -> str:
        return f"{self.webhook_host}{self.tribute_webhook_path}"

    @property
    def oxapay_webhook_url(self) -> str:
        return f"{self.webhook_host}{self.oxapay_webhook_path}"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
