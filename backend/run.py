import os
from urllib.parse import urlsplit

import uvicorn
from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv("../.env")
    url = urlsplit(os.environ["BACKEND_URL"])
    uvicorn.run("app.main:app", host=url.hostname, port=url.port, access_log=False)
