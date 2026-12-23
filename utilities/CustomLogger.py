import logging
import os

import allure

import config.config as config


def custom_logger(name="autotest", level=logging.INFO):
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(level)
    os.makedirs(os.path.join(config.BASE_DIR, "logs"), exist_ok=True)
    fh = logging.FileHandler(os.path.join(config.BASE_DIR, "logs", "automation.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s : %(message)s",
                                      datefmt="%Y-%m-%d %H:%M:%S"))
    logger.addHandler(fh)
    return logger


def allure_logs(text):
    """allure 리포트에 단계(step)로 남긴다"""
    with allure.step(text):
        pass
