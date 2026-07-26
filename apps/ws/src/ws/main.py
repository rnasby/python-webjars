import logging
import os
import shutil
import sys
import tempfile
import zipfile
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.requests import Request
from fastapi.responses import JSONResponse

class Server:
    __logger_is_configured = False

    def __init__(self, app_: FastAPI):
        self.app = app_
        self.logger = Server.get_configured_logger()
        self.module_dir = Path(os.path.abspath(__file__)).parent
        self.data_dir: Path = Path(tempfile.gettempdir() + "/home-app")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.webjars_dir: Path = Path(self.data_dir / "webjars")

    def configure(self):
        self.logger.info(f"""
        Server Traits:
           data_dir: {self.data_dir}
        """)

        self.logger.info("Configuring server...")
        self.mount_webjars()
        self.mount_web()

        # @self.app.get("/")
        # async def root():
        #     return {"Hi"}

        self.logger.info("Server configured and ready; See: http://localhost:9000/index.html")

    def mount_webjars(self):
        """
        Why?: https://www.baeldung.com/maven-webjars
        Webjars downloaded from: https://mvnrepository.com/artifact/org.webjars.npm. (Click on jar file link)
        """
        if self.webjars_dir.exists():
            shutil.rmtree(self.webjars_dir)

        self.webjars_dir.mkdir(parents=True)
        src_webjars_dir = self.module_dir / "webjars"

        for jar in src_webjars_dir.iterdir():
            self.extract_zip_to_dir(jar, self.webjars_dir, f"META-INF/resources/webjars/")
            self.logger.info(f"Installed webjar: {jar}")

        self.app.mount("/webjars", StaticFiles(directory=self.webjars_dir), name="webjars")
        self.logger.info(f"Mounted static files ({self.webjars_dir}) to [/webjars]")

    def mount_web(self):
        web_dir = self.module_dir / "web"
        self.app.mount("/", StaticFiles(directory=web_dir), name="web")
        self.logger.info(f"Mounted static files ({web_dir}) to [/]")

    @staticmethod
    def extract_zip_to_dir(zip_file: Path,
                           explode_dir: Path,
                           src_prefix_filter: str | None = None,
                           recreate_dir: bool = False):

        if not (zip_file.exists()):
            raise FileNotFoundError(f"Zip file {zip_file} does not exist")

        if recreate_dir:
            if explode_dir.exists():
                shutil.rmtree(explode_dir)
            explode_dir.mkdir(parents=True)

        files_extracted: bool = False
        src_prefix_filter_len = len(src_prefix_filter) if src_prefix_filter else 0

        with zipfile.ZipFile(zip_file, 'r') as archive:
            for member in archive.infolist():
                src_file = member.filename

                if not src_prefix_filter:
                    target_file = explode_dir / src_file
                elif not src_file.startswith(src_prefix_filter) or member.is_dir():
                    continue
                else:
                    target_file = explode_dir / member.filename[src_prefix_filter_len:]

                files_extracted = True
                if not target_file.parent.exists():
                    target_file.parent.mkdir(parents=True)

                with archive.open(member) as source:
                    with open(target_file, "wb") as target:
                        target.write(source.read())

        if not files_extracted:
            prefix_msg = "" if not src_prefix_filter else f"; No files had prefix: {src_prefix_filter}"
            raise FileNotFoundError(f"No files extracted{prefix_msg}")

    @staticmethod
    def get_configured_logger():
        logger = logging.getLogger(__name__)
        if Server.__logger_is_configured:
            return logger

        logger.setLevel(logging.INFO)
        log_formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        console = logging.StreamHandler(sys.stdout)
        console.setLevel(logging.INFO)
        console.setFormatter(log_formatter)

        logger.addHandler(console)
        Server.__logger_is_configured = True

        return logger


@asynccontextmanager
async def lifespan(app_: FastAPI):
    server: Server = Server(app)
    server.configure()
    yield
    print("Cleaning up resources...")


LOGGER: logging.Logger = Server.get_configured_logger()
app: FastAPI = FastAPI(title="Home App", lifespan=lifespan)


@app.exception_handler(Exception)
async def global_unhandled_exception_handler(request: Request, exc: Exception):
    LOGGER.error(f"Unhandled error on {request.url.path}: {str(exc)}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "An internal server error occurred"})


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=9000, reload=True, log_config=None, access_log=True)


