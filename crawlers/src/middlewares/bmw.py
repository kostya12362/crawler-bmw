import secrets

from scrapy.http import Request, Response


class BmwScraperHeaderBuildMiddleware:
    headers = {
        'accept': 'application/json, text/plain, */*',
        'accept-language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7,uk;q=0.6',
        'priority': 'u=1, i',
        'referer': 'https://usedcars.bmw.co.uk/result/?page=1&size=23',
        'sec-ch-ua': '"Not:A-Brand";v="99", "Google Chrome";v="145", "Chromium";v="145"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"macOS"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36',
    }

    async def process_request(self, request: Request):
        csrf_token = secrets.token_hex(16)
        request.headers.update(self.headers)
        request.headers.setdefault('x-csrftoken', csrf_token)
        request.cookies['csrftoken'] = csrf_token
        request.cookies['django_language'] = 'en-gb'

    async def process_response(self, response: Response, request: Request):
        if response.status == 403:
            print(response.text)
        return response
