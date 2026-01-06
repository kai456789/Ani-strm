
import asyncio
import aiohttp
import sys
import aiofiles
import json
import os
import xml.dom.minidom
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from loguru import logger

# -----------------------
# 日志設定
# -----------------------
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss:SSS}</green> "
           "<level>{level: <8}</level> "
           "<green>{name}:{function}:{line}</green> - "
           "<level>{message}</level>",
    level="INFO"
)

# -----------------------
# 基本設定
# -----------------------
xmlurl = "https://aniapi.td.ee/ani-download.xml"
ani = "https://ani.td.ee/"

headers = {
    "origin": ani,
    "user-agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/128.0.0.0 Safari/537.36"
    ),
    "Content-Type": "application/json",
}

data = '{"password":"null"}'

# cron：每 50 分鐘
cron = "*/50 * * * *"

# 最大請求重試次數
max_retries = 5

# STRM 檔案輸出目錄（systemd 用 root 執行時可保留）
strm_directory = "/root/strm"
os.makedirs(strm_directory, exist_ok=True)

# -----------------------
# 工具函式
# -----------------------
def Current_Quarter():
    """回傳季度資料夾，例如 2026-1 / 2026-4"""
    return f"{datetime.now().year}-{[m for m in [10, 7, 4, 1] if m <= datetime.now().month][0]}"


async def Fetch_Xml(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()


def Get_Latest_List(dom):
    return [
        {"title": t.firstChild.nodeValue}
        for t in dom.getElementsByTagName("title")
        if t.firstChild
    ]


async def STRM_File(video_url, name, folder, strm_count):
    filename = os.path.join(
        strm_directory,
        folder,
        f"{os.path.splitext(name)[0]}.strm",
    )

    os.makedirs(os.path.dirname(filename), exist_ok=True)

    content = f"{video_url}?d=true"

    if os.path.exists(filename):
        async with aiofiles.open(filename, "r", encoding="utf-8") as f:
            if (await f.read()).strip() == content:
                return strm_count

    async with aiofiles.open(filename, "w", encoding="utf-8") as f:
        await f.write(content)

    logger.info(f"已建立 STRM：{filename}")
    return strm_count + 1


async def Parse_Xml(xml_data):
    dom = xml.dom.minidom.parseString(xml_data)
    rss_list = Get_Latest_List(dom)
    quarter = Current_Quarter()

    logger.info(f"本次處理 {len(rss_list)} 個項目")

    strm_count = 0
    for rss in rss_list:
        strm_count = await STRM_File(
            f"{ani}/{quarter}/{rss['title']}",
            rss["title"],
            quarter,
            strm_count,
        )

    return strm_count


async def _Task():
    xml_data = await Fetch_Xml(xmlurl)
    count = await Parse_Xml(xml_data)
    logger.info(f"本次成功更新 {count} 個 STRM 檔案")


def Run_Task():
    asyncio.run(_Task())


# -----------------------
# 主程式（做法 A）
# -----------------------
if __name__ == "__main__":
    logger.info("ANI 追新番服務啟動")
    logger.info(f"Cron 週期：{cron}")

    # ✅ 啟動立即執行一次
    Run_Task()

    # ✅ 接著進入定時排程
    try:
        from pytz import timezone

        scheduler = BlockingScheduler(
            timezone=timezone("Asia/Shanghai")
        )
    except Exception:
        scheduler = BlockingScheduler()

    scheduler.add_job(
        Run_Task,
        trigger=CronTrigger.from_crontab(cron),
    )

    scheduler.start()
