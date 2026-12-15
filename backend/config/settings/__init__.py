import os

if os.environ.get("DJANGO_SETTINGS_MODULE", "config.settings") == "config.settings":
    _env = os.getenv("DJANGO_ENV", "").strip().lower()

    if _env == "test":
        from .test import *  # noqa: F401, F403
    elif _env == "development":
        from .development import *  # noqa: F401, F403
    elif _env == "production":
        from .production import *  # noqa: F401, F403
    elif os.getenv("DEBUG", "False") == "True":
        from .development import *  # noqa: F401, F403
    else:
        from .production import *  # noqa: F401, F403
