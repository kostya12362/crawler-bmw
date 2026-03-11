import logging
import random

from scrapy.http import Request

logger = logging.getLogger(__name__)

class RandomUserAgentMiddleware:

    USER_AGENTS = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:146.0) Gecko/20100101 Firefox/146.0",
    )

    def __init__(self, enabled: bool):
        self.enabled = enabled

    @classmethod
    def from_crawler(cls, crawler):
        enabled = crawler.settings.getbool("RANDOM_USER_AGENT_ENABLED", True)
        return cls(enabled=enabled)

    def process_request(self, request: Request):
        if not self.enabled:
            return

        user_agent = random.choice(self.USER_AGENTS)
        request.headers["User-Agent"] = user_agent
        logger.debug(f"Selected User-Agent: {user_agent}")
