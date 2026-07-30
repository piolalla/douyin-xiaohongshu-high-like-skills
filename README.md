# 抖音 / 小红书高赞内容采集 Skills

两个可供 Codex 使用的高赞内容采集 Skill：

- `collect-douyin-high-like-posts`：搜索、核实并整理抖音高赞内容。
- `collect-xiaohongshu-high-like-posts`：搜索、核实并整理小红书高赞内容。

支持指定人物、起始日期和最低点赞数，并输出带链接的榜单及高清图片。

## 安装

下载本仓库后，把 `skills` 目录中的两个文件夹复制到：

```text
~/.codex/skills/
```

最终目录应当是：

```text
~/.codex/skills/collect-douyin-high-like-posts/
~/.codex/skills/collect-xiaohongshu-high-like-posts/
```

重新打开 Codex 或新建一个任务后即可使用。

## 最简调用模板

同时采集两个平台：

```text
$collect-douyin-high-like-posts
$collect-xiaohongshu-high-like-posts

请分别整理【人物】在抖音和小红书上【日期】之后、点赞超过【数量】的相关内容，并生成带链接的榜单和高清图片。请尽量查全，并核实发布时间和点赞数。
```

只采集抖音：

```text
$collect-douyin-high-like-posts

请整理【人物】在抖音上【日期】之后、点赞超过【数量】的相关内容，并生成带链接的榜单和高清图片。
```

只采集小红书：

```text
$collect-xiaohongshu-high-like-posts

请整理【人物】在小红书上【日期】之后、点赞超过【数量】的相关内容，并生成带链接的榜单和高清图片。
```

## 示例

```text
$collect-douyin-high-like-posts
$collect-xiaohongshu-high-like-posts

请分别整理【宋威龙】在抖音和小红书上【2026年7月1日】之后、点赞超过【10万】的相关内容，并生成带链接的榜单和高清图片。请尽量查全，并核实发布时间和点赞数。
```

## 使用提示

- 平台可能要求登录；请在 Codex 使用的浏览器中自行登录。
- 点赞数会随时间变化，结果以采集时页面显示为准。
- 请遵守平台规则，并仅将结果用于合法、合理的用途。
- 仓库不包含任何 Cookie、密码、账号信息或实际采集结果。

## 仓库结构

```text
.
├── README.md
├── templates/
│   └── prompts.md
└── skills/
    ├── collect-douyin-high-like-posts/
    └── collect-xiaohongshu-high-like-posts/
```

## License

MIT
