from paths import CONFIG_PATH, DB_PATH

print(CONFIG_PATH.is_file() and DB_PATH.is_file())
