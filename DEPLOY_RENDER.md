# Render 免费部署说明

目标：把这个高考志愿辅助工具部署到 Render，得到一个公网 HTTPS 地址。部署完成后，你的电脑不用开着，朋友也能访问。

## 先知道限制

- 免费 Web Service 长时间没人访问会休眠，朋友第一次打开可能要等几十秒。
- 免费服务的运行磁盘不是永久数据库，网页里点“刷新官方来源”后产生的新数据，平台重启后可能丢失。
- 当前仓库会带上 `data/admissions.db` 作为启动数据，里面已有 23,131 条浙江考试院投档记录。
- 不要在 Render 后台填 API Key、密码等敏感信息，除非你明确要接真实 AI。

## 你需要准备

1. 一个 GitHub 账号。
2. 一个 Render 账号：https://render.com
3. 把这个项目推到 GitHub 仓库。

## Render 上怎么点

1. 登录 Render。
2. 点 `New +`。
3. 选 `Blueprint`。
4. 连接你的 GitHub 账号。
5. 选择这个项目仓库。
6. Render 会自动读取 `render.yaml`。
7. 确认服务名是 `gaokao-volunteer-tool`。
8. 计划选择 `Free`。
9. 点创建/部署。

部署成功后，Render 会给你一个类似这样的地址：

```text
https://gaokao-volunteer-tool.onrender.com
```

打开这个地址，如果能看到高考志愿工具页面，就可以发给朋友。

## Render 如果不用 Blueprint

也可以点 `New +` -> `Web Service`，然后手动填写：

```text
Runtime: Python
Build Command: pip install -r requirements.txt
Start Command: gunicorn backend.app:app --bind 0.0.0.0:$PORT
Health Check Path: /api/health
Plan: Free
```

## 验证

部署完成后，打开：

```text
https://你的服务名.onrender.com/api/health
```

正常会看到包含 `"status":"ok"` 的内容。
