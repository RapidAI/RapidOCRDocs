"""将博客文件对 i18n 插件隐藏，使二者可以共存。

Material 的 blog 插件与 mkdocs-static-i18n 不兼容：两者同时启用时博客页面会渲染为空
（ultrabug/mkdocs-static-i18n#283）。因此博客只保留默认语言（中文），并在 i18n 插件
运行期间把博客文件从文件列表中摘出，运行结束后在每次构建中放回，保持默认语言的
目标 URL，避免译文页面生成失效的 `.md` 链接。

Hides the blog files from the i18n plugin so that both can be used together.

The Material blog plugin is not compatible with mkdocs-static-i18n: when both are
enabled the blog renders empty (ultrabug/mkdocs-static-i18n#283). Blog posts are
therefore kept in the default language only, detached from the file list while the
i18n plugin runs, and reattached in every build with default-language URLs so
translated pages do not emit broken `.md` links.

Adapted from a hook by Kamil Krzyśków (HRY), MIT licensed, originally written for
the Gothic Modding Community.
"""

from mkdocs import plugins
from mkdocs.structure.files import File, Files

BLOG_FILES: list[File] = []
"""Blog files removed from the build, kept between the two events below."""


def _default_locale(config) -> str:
    """Return the i18n plugin's default locale for default-language blog files."""
    for plugin in config.plugins.values():
        default_language = getattr(plugin, "default_language", None)
        if default_language:
            return default_language
    return "zh"


def _blog_prefixes(config) -> tuple[str, ...]:
    """Return the `blog_dir` of every enabled blog plugin, as path prefixes.

    Detection is based on the config attribute rather than the plugin name, which
    differs between `blog` and `material/blog` depending on how it is declared.
    """
    prefixes = []
    for plugin in config.plugins.values():
        blog_dir = getattr(getattr(plugin, "config", None), "blog_dir", None)
        if blog_dir:
            prefixes.append(blog_dir.rstrip("/") + "/")
    return tuple(prefixes)


@plugins.event_priority(-95)
def _detach_blog_files(files: Files, config, *_, **__) -> Files:
    """Runs after the blog plugin (-50) and before the i18n plugin (-100)."""
    global BLOG_FILES
    BLOG_FILES = []

    prefixes = _blog_prefixes(config)
    if not prefixes:
        return files

    kept = []
    for file in files:
        if file.src_uri.startswith(prefixes):
            BLOG_FILES.append(file)
        else:
            kept.append(file)
    return Files(kept)


@plugins.event_priority(-105)
def _reattach_blog_files(files: Files, config, *_, **__) -> Files:
    """Reattach blog files after i18n, in every language build.

    Keeping the files in the collection lets the nav and translated pages
    resolve blog/changelog links instead of emitting raw `.md` paths.
    """
    default_locale = _default_locale(config)
    for file in BLOG_FILES:
        # Files detached before mkdocs-static-i18n.on_files do not receive the
        # metadata that its i18n sitemap expects. Blog content intentionally
        # remains in the default language, so provide the corresponding
        # self-alternate before putting it back into the final file collection.
        if not hasattr(file, "alternates"):
            file.alternates = {default_locale: file}
        files.append(file)
    return files


on_files = plugins.CombinedEvent(_detach_blog_files, _reattach_blog_files)
