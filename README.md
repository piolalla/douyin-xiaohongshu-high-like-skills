# Douyin & Xiaohongshu High-Like Post Collection Skills
# 抖音 / 小红书高赞内容采集 Skills

Two reusable Codex Skills for collecting, verifying, ranking, and visualizing high-like posts about a named person.

两个可复用的 Codex Skill，用于采集、核实、排行和可视化指定人物的高赞内容。

- `collect-douyin-high-like-posts`: Collects high-like Douyin posts.
- `collect-douyin-high-like-posts`：采集抖音高赞内容。
- `collect-xiaohongshu-high-like-posts`: Collects high-like Xiaohongshu posts.
- `collect-xiaohongshu-high-like-posts`：采集小红书高赞内容。

You can specify the person, start date, and minimum like count, then generate a linked ranking and high-resolution image.

你可以指定人物、起始日期和最低点赞数，并生成带链接的榜单和高清图片。

## Installation
## 安装

Download this repository and copy the two folders inside `skills` to:

下载本仓库，然后把 `skills` 目录中的两个文件夹复制到：

```text
~/.codex/skills/
```

The final directory structure should be:

最终目录结构应当是：

```text
~/.codex/skills/collect-douyin-high-like-posts/
~/.codex/skills/collect-xiaohongshu-high-like-posts/
```

Restart Codex or start a new task, and the two Skills will be available.

重新打开 Codex 或新建任务后，即可使用这两个 Skill。

## Minimal Prompt Templates
## 最简调用模板

Use both platforms together:

同时采集两个平台：

```text
$collect-douyin-high-like-posts
$collect-xiaohongshu-high-like-posts

请分别整理【人物】在抖音和小红书上【日期】之后、点赞超过【数量】的相关内容，并生成带链接的榜单和高清图片。请尽量查全，并核实发布时间和点赞数。
```

Use Douyin only:

只采集抖音：

```text
$collect-douyin-high-like-posts

请整理【人物】在抖音上【日期】之后、点赞超过【数量】的相关内容，并生成带链接的榜单和高清图片。
```

Use Xiaohongshu only:

只采集小红书：

```text
$collect-xiaohongshu-high-like-posts

请整理【人物】在小红书上【日期】之后、点赞超过【数量】的相关内容，并生成带链接的榜单和高清图片。
```

## Example: Song Weilong
## 示例：宋威龙

The following prompt collects Song Weilong posts published after July 1, 2026, with more than 100,000 likes.

下面的调用示例用于采集宋威龙在 2026 年 7 月 1 日之后发布、点赞超过 10 万的内容。

```text
$collect-douyin-high-like-posts
$collect-xiaohongshu-high-like-posts

请分别整理【宋威龙】在抖音和小红书上【2026年7月1日】之后、点赞超过【10万】的相关内容，并生成带链接的榜单和高清图片。请尽量查全，并核实发布时间和点赞数。
```

### Example Outputs
### 示例输出

The example covers July 1–25, 2026, and contains 53 Douyin entries and 3 Xiaohongshu entries above the selected threshold.

该示例统计时间为 2026 年 7 月 1 日至 25 日，包含 53 条抖音内容和 3 条达到筛选线的小红书内容。

#### Douyin Ranking
#### 抖音高赞内容榜

[Open the full-resolution Douyin image.](examples/song-weilong/douyin-high-like-ranking.jpg)

[打开抖音高清原图。](examples/song-weilong/douyin-high-like-ranking.jpg)

![Song Weilong Douyin high-like ranking](examples/song-weilong/douyin-high-like-ranking.jpg)

#### Xiaohongshu Ranking
#### 小红书高赞内容榜

[Open the full-resolution Xiaohongshu image.](examples/song-weilong/xiaohongshu-high-like-ranking.jpg)

[打开小红书高清原图。](examples/song-weilong/xiaohongshu-high-like-ranking.jpg)

![Song Weilong Xiaohongshu high-like ranking](examples/song-weilong/xiaohongshu-high-like-ranking.jpg)

## Notes
## 使用提示

The platforms may require authentication, so sign in through the browser used by Codex when necessary.

平台可能要求登录，请按需在 Codex 使用的浏览器中自行登录。

Like counts change over time, so each result reflects the values shown during collection.

点赞数会随时间变化，每次结果以采集时页面显示为准。

Follow the platform rules and use the results only for lawful and reasonable purposes.

请遵守平台规则，并仅将结果用于合法、合理的用途。

This repository does not contain cookies, passwords, account information, browser logs, or private collection data.

本仓库不包含 Cookie、密码、账号信息、浏览日志或私人采集数据。

## Repository Structure
## 仓库结构

```text
.
├── README.md
├── LICENSE
├── examples/
│   └── song-weilong/
│       ├── douyin-high-like-ranking.jpg
│       └── xiaohongshu-high-like-ranking.jpg
├── templates/
│   └── prompts.md
└── skills/
    ├── collect-douyin-high-like-posts/
    └── collect-xiaohongshu-high-like-posts/
```

## License
## 许可证

This project is available under the MIT License.

本项目采用 MIT 许可证。
