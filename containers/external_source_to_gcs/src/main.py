import json
import argparse
import sys
from data_downloader.download_manager import DownloadDataManager
from commons.logger import logger

log = logger.get_logger(__name__)


def arg_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output_bucket", action="store", required=True)
    parser.add_argument("--output_folder_path", action="store", required=True)
    parser.add_argument("--source", action="store", required=True)
    parser.add_argument("--project_id", action="store", required=True)
    parser.add_argument("--details", action="store", type=json.loads, required=True)

    return parser.parse_args()


def main() -> None:
    try:
        args = vars(arg_parser())
        download_data_manager = DownloadDataManager(args)
        download_data_manager.execute()
        sys.exit(0)
    except Exception as ex:
        log.error("Error in data downloading %s", ex, exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
