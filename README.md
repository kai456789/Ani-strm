# Ani-strm

AI修正自用 一个将aniopen新番剧全部转成strm 

一执行只追新 无选项  

存放目录 /root/strm 执行会先跑一次 后面定时50分钟一次 

感谢 Kaery40大佬 开发借鉴

<div align="center">
	<img src="./1.png">
</div>
<div align="center">
	<img src="./3.png">
</div>
<div align="center">
	<img src="./2.png">
</div>

> 非常感谢 [aniopen](https://openani.an-i.workers.dev/) TG:[Channel_ANi](https://t.me/channel_ani)

> [测试站](https://0m.ee/)
## 📜公告通知

- 本程序为开源项目，不接受任何形式的催单和索取行为，更不容许存在付费内容
- 本程序仅供学习交流，请勿用于非法用途

## 🧑‍🏭准备工作

- Python3以上
- 安装依赖

```shell script
- pip3 install aiohttp aiofiles loguru apscheduler
```

- 运行程序

```shell script
- python3 aninewai.py
```

## 注意事项

###### 1.提示没有兼容的流
###### 解决方法进入容器内部执行以下代码

```shell script
- docker exec -it emby容器名 /bin/sh
- cp /system/dashboard-ui/modules/htmlvideoplayer/basehtmlplayer.js /system/dashboard-ui/modules/htmlvideoplayer/basehtmlplayer.js_backup
- sed -i 's/mediaSource\.IsRemote&&"DirectPlay"===playMethod?null:"anonymous"/null/g' /system/dashboard-ui/modules/htmlvideoplayer/basehtmlplayer.js
```
此方法来自https://github.com/bpking1/embyExternalUrl/blob/main/FAQ.md

systemd 服務檔 自启动
請建立或修改 systemd 服務檔為：
nano /etc/systemd/system/aninewai.service

[Unit]
Description=ANI 追新番 STRM 自動更新服務
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /root/aninewai.py
WorkingDirectory=/root
User=root
Group=root
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target

啟用 / 重載 / 啟動服務
依序執行：
sudo systemctl daemon-reload
sudo systemctl enable aninewai.service
sudo systemctl start aninewai.service

檢查狀態：
systemctl status aninewai.service
即時看 log（非常推薦第一次跑時開著）：
journalctl -u aninewai.service -f

