# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

import logging
import logging.config

from app.core.config import settings

# Configure logging
logging.config.dictConfig(
    {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            },
            "detailed": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s() - %(message)s",
            },
        },
        "handlers": {
            "default": {
                "formatter": "default",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stderr",
            },
            "file": {
                "formatter": "detailed",
                "class": "logging.FileHandler",
                "filename": "logs/app.log",
            },
        },
        "loggers": {
            "": {
                "handlers": ["default", "file"],
                "level": settings.LOG_LEVEL,
            },
        },
    }
)

logger = logging.getLogger(__name__)
