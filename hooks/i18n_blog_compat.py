"""让 Material blog 插件与 mkdocs-static-i18n 共存。

Material 的 blog 插件与 mkdocs-static-i18n 不兼容：两者同时启用时博客页面会渲染为空
（ultrabug/mkdocs-static-i18n#283）。解决办法是在 i18n 插件运行期间把 blog 文件摘出，
之后在每次语言构建中放回。

mkdocs-static-i18n 的 `reconfigure_material_blog()` 只处理 URL 以 `blog/` 开头的文件。
本项目还有第二个 blog 插件（`blog_dir: changelog`），这些文件如果不做同样的处理，
就会被英文构建覆盖到根路径，并拿到错误的语言切换链接。这里在 `on_nav` 中补齐这部分。

Hides blog files from the i18n plugin so both can coexist, then reattaches them in
every locale build. The i18n plugin only reconfigures URLs under `blog/`; extra blog
directories such as `changelog/` are reconfigured here to avoid root-path overwrites
and stale language-switcher links.

Adapted from a hook by Kamil Krzyśków (HRY), MIT licensed, originally written for
the Gothic Modding Community.
"""

import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from mkdocs import plugins
from mkdocs.structure.files import File, Files
from mkdocs_static_i18n import folder, is_relative_to, suffix

BLOG_FILES: list[File] = []
"""Blog files removed from the build, kept between the two events below."""


def _i18n_plugin(config):
    """Return the active mkdocs-static-i18n plugin instance, if any."""
    for plugin in config.plugins.values():
        if hasattr(plugin, "current_language") and hasattr(plugin, "default_language"):
            return plugin
    return None


def _default_locale(config) -> str:
    """Return the i18n plugin's default locale."""
    plugin = _i18n_plugin(config)
    return plugin.default_language if plugin and plugin.default_language else "zh"


def _current_locale(config) -> str:
    """Return the locale currently being built."""
    plugin = _i18n_plugin(config)
    if plugin and plugin.current_language:
        return plugin.current_language
    return _default_locale(config)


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


def _extra_blog_prefixes(config) -> tuple[str, ...]:
    """Blog directories not handled by mkdocs-static-i18n itself."""
    return tuple(prefix for prefix in _blog_prefixes(config) if prefix != "blog/")


def _i18n_file_factory(plugin):
    """Match the i18n plugin's docs_structure setting."""
    if getattr(plugin.config, "docs_structure", "suffix") == "folder":
        return folder.create_i18n_file
    return suffix.create_i18n_file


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

    Keeping the files in the collection lets nav and translated pages resolve
    blog/changelog links instead of emitting raw `.md` paths.
    """
    current_locale = _current_locale(config)
    for file in BLOG_FILES:
        # Files detached before mkdocs-static-i18n.on_files do not receive the
        # metadata that its i18n sitemap expects. Provide a self-alternate; the
        # remaining locales are filled in by on_nav below.
        file.alternates = {current_locale: file}
        files.append(file)
    return files


@plugins.event_priority(-105)
def on_nav(nav, config, files):
    """Apply i18n URL/alternate handling to extra blog directories.

    Mirrors `mkdocs_static_i18n.I18n.reconfigure_material_blog()`, which is
    hardcoded to `blog/` and therefore skips a second blog such as `changelog/`.
    """
    plugin = _i18n_plugin(config)
    prefixes = _extra_blog_prefixes(config)
    if plugin is None or not prefixes:
        return nav

    create_i18n_file = _i18n_file_factory(plugin)
    i18n_src_uris = {}
    i18n_alternate_src_uris = defaultdict(list)

    for file in files:
        if not any(is_relative_to(file.url, prefix) for prefix in prefixes):
            continue

        i18n_file = create_i18n_file(
            file,
            plugin.current_language,
            plugin.default_language,
            plugin.all_languages,
            config,
        )
        i18n_src_uris[i18n_file.norm_src_uri] = file
        i18n_alternate_src_uris[i18n_file.norm_src_uri].append(
            File(
                file.src_path,
                config.docs_dir,
                file.dest_path,
                config.use_directory_urls,
                dest_uri=file.dest_uri,
                inclusion=file.inclusion,
            )
        )

        file.abs_dest_path = i18n_file.abs_dest_path
        file.alternates = {plugin.current_language: file}
        file.dest_uri = i18n_file.dest_uri
        file.locale = i18n_file.locale
        file.locale_alternate_of = plugin.current_language
        file.norm_src_uri = i18n_file.norm_src_uri
        file.url = i18n_file._get_url(config.use_directory_urls)
        if file.page:
            file.page._set_canonical_url(config.get("site_url", None))

    plugin.reconfigure_files_alternates(
        i18n_src_uris, i18n_alternate_src_uris, config, create_i18n_file
    )
    plugin.i18n_files_per_language[plugin.current_language] = files.documentation_pages()
    return nav


DEFAULT_404: bytes | None = None
"""Default-locale 404.html kept for restoring the root file."""

RENDERED_404: dict[str, bytes] = {}
"""Rendered 404.html per locale, captured before the file is overwritten."""


def on_pre_build(config, **_):
    """Reset cached 404.html only for a fresh default-locale build."""
    global DEFAULT_404
    if _current_locale(config) == _default_locale(config):
        DEFAULT_404 = None
        RENDERED_404.clear()


def on_post_template(output, template_name, config):
    """Capture 404.html with language links pinned to each locale homepage."""
    if template_name != "404.html":
        return output

    base_url = urlsplit(config.site_url or "/").path.rstrip("/")
    default_locale = _default_locale(config)

    def _homepage(match):
        locale = match.group("lang")
        link = base_url + ("" if locale == default_locale else f"/{locale}") + "/"
        return f'{match.group("before")}{link}{match.group("after")}'

    pattern = (
        r'(?P<before><a href=")[^"]*'
        r'(?P<after>" hreflang="(?P<lang>[^"]+)" class="md-select__link">)'
    )
    output = re.sub(pattern, _homepage, output)
    RENDERED_404[_current_locale(config)] = output.encode("utf-8")
    return output


@plugins.event_priority(0)
def on_post_build(config):
    """Keep root 404.html in the default locale and save translated copies."""
    global DEFAULT_404

    site_dir = Path(config.site_dir)
    root_404 = site_dir / "404.html"
    if not root_404.exists():
        return

    locale = _current_locale(config)
    rendered = RENDERED_404.get(locale)
    default_locale = _default_locale(config)

    if locale == default_locale:
        if rendered is not None:
            DEFAULT_404 = rendered
            root_404.write_bytes(rendered)
        else:
            DEFAULT_404 = root_404.read_bytes()
        return

    locale_404 = site_dir / locale / "404.html"
    locale_404.parent.mkdir(parents=True, exist_ok=True)
    if rendered is not None:
        locale_404.write_bytes(rendered)
    else:
        locale_404.write_bytes(root_404.read_bytes())
    if DEFAULT_404 is not None:
        root_404.write_bytes(DEFAULT_404)


on_files = plugins.CombinedEvent(_detach_blog_files, _reattach_blog_files)
