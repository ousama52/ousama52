"""Render the repository README into the development-only overview preview."""
from pathlib import Path
import re

import markdown

root = Path(__file__).resolve().parents[1]
content = markdown.markdown((root/"README.md").read_text(encoding="utf-8"),extensions=["tables"])
content = re.sub(r'src="assets/', 'src="../assets/', content)
content = content.replace('href="https://ousama52.github.io/ousama52/"','href="../docs/"')
preview = f'''<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Nexus Archive · Profile Preview</title><link rel="stylesheet" href="style.css"></head>
<body>
<header><div class="top"><a class="brand" href="https://github.com/">GitHub</a><span>/</span><a class="brand" href="https://github.com/ousama52">ousama52</a><span class="preview-note">LOCAL PROFILE PREVIEW</span></div>
<div><nav aria-label="Profile navigation"><a aria-current="page" href="./">Overview</a><a href="https://github.com/ousama52?tab=repositories">Repositories</a><a href="https://github.com/ousama52?tab=projects">Projects</a><a href="https://github.com/ousama52?tab=stars">Stars</a></nav></div></header>
<main class="layout">
<aside aria-label="Profile sidebar"><div class="avatar" role="img" aria-label="Existing profile avatar placeholder">MYH</div><h1>Min Ye Htut</h1><p>@ousama52</p><p>Software Engineer · Japan</p></aside>
<div><section class="box" aria-label="Profile README"><div class="path">ousama52 / README.md</div>
<article>{content}</article></section>
<section class="box lower"><h2>Example pinned repositories</h2><div class="pins"><a href="https://github.com/ousama52/TelegramBot">TelegramBot</a><a href="https://github.com/ousama52/Telegram-Memo">Telegram-Memo</a></div></section>
<section class="box lower activity"><h2>Contribution activity</h2><p><a href="https://github.com/ousama52#year-list-container">Open GitHub’s native calendar</a></p><img src="../assets/contribution-matrix.svg" alt="Observed public event matrix for the last 84 days"></section>
</div></main></body></html>'''
(root/"preview"/"index.html").write_text(preview,encoding="utf-8")
