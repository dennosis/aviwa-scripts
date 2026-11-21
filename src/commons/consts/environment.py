import os


class PathConsts:
    DATA_PATH = os.environ["DATA_PATH"]
    BRONZE_DATA_PATH = f"{DATA_PATH}/bronze"
    SILVER_DATA_PATH = f"{DATA_PATH}/silver"
    GOLD_DATA_PATH = f"{DATA_PATH}/gold"
    MODELS_PATH = os.environ["MODELS_PATH"]


class GbsConsts:
    USER = os.environ["GBS_USER"]
    PASSWORD = os.environ["GBS_PASSWORD"]


class WixConsts:
    API_URL = os.environ["WIX_API_URL"]
    ACCOUNT_ID = os.environ["WIX_ACCOUNT_ID"]
    SITE_ID = os.environ["WIX_SITE_ID"]
    API_KEY = os.environ["WIX_API_KEY"]


class AvwSkpConsts:
    API_URL = os.environ["AVW_SKP_API_URL"]
