
# Test Task
### 1. Setup project
After clone repo and open dir.
```bash
cd ./crawlers
```

```bash
python3.12 -m venv venv
source venv/bin/activate
poetry install
```

### 2. Run crawler
```bash
cd ./src
poetry run scrapy crawl bmw -L INFO
```