import requests
import json
from bs4 import BeautifulSoup
from sphinx.util import logging
from . import common
from sphinx.util.typing import ExtensionMetadata
from sphinx.application import Sphinx
from docutils import nodes
from typing import cast
from collections.abc import Callable

cache: dict[str, str] = {}
logger = logging.getLogger(__name__)


def log_warning(pagename: str, err: str, title: str) -> None:
    msg = pagename + ": " + err
    if title:
        msg += "\nUsing backup link text instead: " + title
    logger.warning(msg, type="canonical-sphinx-extensions", subtype="linktext")


def setup_func(
    app: Sphinx,
    pagename: str,
    templatename: str,
    context: dict[str, str | dict[str, str] | Callable[[str], str]],
    doctree: nodes.document,
) -> None:
    def discourse_links(IDlist: str) -> str:
        if context["discourse_prefix"] and IDlist:
            posts = IDlist.strip().replace(" ", "").split(",")

            linklist = "<ul>"

            for post in posts:
                title = ""
                postID = post

                # determine the linkurl (which Discourse to link to)
                # and strip this information from the postID
                if isinstance(context["discourse_prefix"], dict):
                    ID = post.split(":")
                    if len(ID) == 1:
                        linkurl = cast(list[str], context["discourse_prefix"].values())[
                            0
                        ]
                    elif ID[0] in context["discourse_prefix"]:
                        linkurl = cast(dict[str, str], context["discourse_prefix"])[  # type: ignore[redundant-cast]
                            ID[0]
                        ]
                        postID = ID[1]
                    else:
                        logger.warning(
                            f"{pagename}: Discourse prefix {ID[0]} is not defined."
                        )
                        continue
                else:
                    linkurl = str(context["discourse_prefix"])

                # determine the title (and maybe strip it from the postID)
                if post in cache:
                    title = cache[post]
                elif postID.startswith("[") and postID.endswith(")"):
                    split = postID.partition("](")
                    title = split[0][1:]
                    postID = split[2][:-1]
                else:
                    if postID.startswith("{") and postID.endswith(")"):
                        split = postID.partition("}(")
                        # if a backup link text exist, fall back on it if no
                        # other title can be retrieved
                        title = split[0][1:]
                        postID = split[2][:-1]

                    try:
                        r = requests.get(f"{linkurl}{postID}.json")
                        r.raise_for_status()
                        title = json.loads(r.text)["title"]
                        cache[post] = title
                    except requests.HTTPError as err:
                        log_warning(pagename, str(err), title)
                    except requests.ConnectionError as err:
                        log_warning(pagename, str(err), title)

                if title:
                    linklist += f'<li><a href="{linkurl}{postID}" target="_blank">'
                    linklist += f"{title}</a></li>"

            linklist += "</ul>"

            return linklist

        return ""

    def related_links(linklist: str) -> str:
        if linklist:
            links = linklist.strip().replace(" ", "").split(",")

            linklist = "<ul>"

            for link in links:
                title = ""

                if link in cache:
                    title = cache[link]
                elif link.startswith("[") and link.endswith(")"):
                    split = link.partition("](")
                    title = split[0][1:]
                    link = split[2][:-1]
                else:
                    if link.startswith("{") and link.endswith(")"):
                        split = link.partition("}(")
                        # if a backup link text exist, fall back on it if no
                        # other title can be retrieved
                        title = split[0][1:]
                        link = split[2][:-1]

                    try:
                        r = requests.get(link)
                        r.raise_for_status()
                        soup = BeautifulSoup(r.text, "html.parser")
                        if soup.title is None:
                            log_warning(
                                pagename, link + " doesn't have a title.", title
                            )
                        else:
                            title = soup.title.get_text()
                            cache[link] = title
                    except requests.HTTPError as err:
                        log_warning(pagename, str(err), title)
                    except requests.ConnectionError as err:
                        log_warning(pagename, str(err), title)

                if title:
                    linklist += f'<li><a href="{link}" target="_blank">'
                    linklist += f"{title}</a></li>"

            linklist += "</ul>"

            return linklist

        return ""

    context["discourse_links"] = discourse_links
    context["related_links"] = related_links


def setup(app: Sphinx) -> ExtensionMetadata:
    app.connect("html-page-context", setup_func)  # type: ignore[reportUnknownMemberType]
    common.add_css(app, "related-links.css")

    return {"version": "0.1", "parallel_read_safe": True, "parallel_write_safe": True}
