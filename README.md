# 上课提醒（GitHub Actions）

每个工作日北京时间 09:00（UTC 01:00）运行 `scripts/remind.py`，读取 `schedule.json`，
把当天课程通过 Telegram 和邮件发给你。周五会附上一句提醒：把下周课表发过来更新。

## 一、需要的 Secrets（仓库 Settings → Secrets and variables → Actions）

| 名称 | 说明 | 示例 |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | BotFather 给你的 bot token | `123456:ABC...` |
| `TELEGRAM_CHAT_ID` | 你的 Telegram 数字 chat id | `123456789` |
| `SMTP_HOST` | 邮箱 SMTP 服务器 | `smtp.qq.com` / `smtp.163.com` / `smtp.gmail.com` |
| `SMTP_PORT` | `465`（SSL）或 `587`（STARTTLS） | `465` |
| `SMTP_USER` | 发件邮箱地址 | `you@qq.com` |
| `SMTP_PASS` | 邮箱 **授权码 / 应用专用密码**（不是登录密码） | — |
| `MAIL_FROM` | 可选，默认等于 `SMTP_USER` | — |
| `MAIL_TO` | 收件邮箱，多个用英文逗号分隔 | `you@qq.com` |

只配 Telegram 或只配邮件也可以，缺哪个就跳过哪个。

## 二、课表数据

编辑 `schedule.json`：`weeks` 的键是那一周的**周一日期**，`days` 里按日期列当天课程：

```json
"2026-12-22": [
  { "periods": "5-6节", "course": "马克思主义基本原理", "room": "A4-302" }
]
```

当天没有课就写 `[]`；整周没录入时会发一条「本周课表还没更新」的提示。

## 三、手动测试

仓库 Actions 页面 → class-reminder → Run workflow，可在 `force_date` 填任意日期试跑。

## 注意

- GitHub 定时任务可能有几分钟到十几分钟的延迟；仓库 60 天无提交会被暂停定时任务，每周更新课表即可保持活跃。
- 不要把 token / 授权码写进代码或提交到仓库，只放在 Secrets 里。
