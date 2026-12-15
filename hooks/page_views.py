# -*- encoding: utf-8 -*-
"""在文章页元信息栏注入阅读数，由 counter.js 填入实际数值。

支持 Material 两种元信息栏：
- 博客文章（blog-post.html）：.md-post__meta 侧栏
- 普通页面：<aside class="md-source-file">
无元信息栏时降级到 h1 之后。
"""

import re

# Material Design eye 图标
EYE_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
    '<path d="M12 4.5C7 4.5 2.73 7.61 1 12c1.73 4.39 6 7.5 11 7.5'
    "s9.27-3.11 11-7.5c-1.73-4.39-6-7.5-11-7.5M12 17c-2.76 0-5-2.24-5-5"
    "s2.24-5 5-5 5 2.24 5 5-2.24 5-5 5m0-8c-1.66 0-3 1.34-3 3"
    's1.34 3 3 3 3-1.34 3-3-1.34-3-3-3z"/></svg>'
)

VIEW_ID = "page-view-count"

# 博客文章侧栏（blog-post.html 的 md-post__meta）
POST_FACT = (
    '<li class="md-nav__item">'
    '<div class="md-nav__link">'
    '<span class="md-icon" title="阅读数">' + EYE_SVG + "</span>"
    '<span class="md-ellipsis">阅读数：<span id="' + VIEW_ID + '">-</span> 次</span>'
    "</div>"
    "</li>"
)

# 普通页面元信息栏（md-source-file）
SOURCE_FACT = (
    '<span class="md-source-file__fact">'
    '<span class="md-icon" title="阅读数">' + EYE_SVG + "</span>"
    '<span>阅读数：<span id="' + VIEW_ID + '">-</span> 次</span>'
    "</span>"
)

# 降级：无元信息栏时插到 h1 后
VIEW_FALLBACK = (
    '<p class="page-views">本文阅读数：<span id="' + VIEW_ID + '">-</span> 次</p>'
)

# 只给博客文章注入（changelog 也是 blog 插件生成的文章）
POST_PREFIXES = ("blog/posts/", "changelog/")


def on_post_page(output_content: str, page, config, **kwargs) -> str:
    if VIEW_ID in output_content:  # 幂等
        return output_content

    src = (getattr(getattr(page, "file", None), "src_uri", "") or "").replace("\\", "/")
    if not src.startswith(POST_PREFIXES):
        return output_content

    # 1) 博客文章侧栏：注入到 md-post__meta 的第二个 ul.md-nav__list（事实列表）
    match = re.search(
        r'(<ul class="md-post__meta md-nav__list">.*?<ul class="md-nav__list">)',
        output_content,
        re.DOTALL,
    )
    if match:
        return output_content[: match.end()] + POST_FACT + output_content[match.end() :]

    # 2) 普通页面元信息栏
    match = re.search(r'(<aside class="md-source-file">)', output_content)
    if match:
        return (
            output_content[: match.end()] + SOURCE_FACT + output_content[match.end() :]
        )

    # 3) 降级：h1 之后
    match = re.search(r"(<h1[^>]*>.*?</h1>)", output_content, re.DOTALL)
    if match:
        return (
            output_content[: match.end()]
            + VIEW_FALLBACK
            + output_content[match.end() :]
        )
    return output_content
