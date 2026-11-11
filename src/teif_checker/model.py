"""Core data model: findings, rule metadata and the parsed document."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from lxml import etree

DS_NS = "http://www.w3.org/2000/09/xmldsig#"
XADES_NS = "http://uri.etsi.org/01903/v1.3.2#"
NS = {"ds": DS_NS, "xades": XADES_NS}

ERROR = "error"
WARNING = "warning"
INFO = "info"


@dataclass(frozen=True)
class RuleInfo:
    """Static description of one check.

    ``inferred`` marks checks that no official text mandates: they are derived
    from the specification's definitions and are never reported as errors.
    """

    severity: str
    layer: str
    source: str
    fr: str
    en: str
    inferred: bool = False


@dataclass
class Finding:
    code: str
    severity: str
    layer: str
    message: str
    source: str
    path: str = ""
    line: int | None = None
    value: str | None = None
    inferred: bool = False
    params: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class _SafeDict(dict):
    def __missing__(self, key: str) -> str:  # keep unknown placeholders visible
        return "{" + key + "}"


def make_finding(
    code: str,
    info: RuleInfo,
    *,
    lang: str = "fr",
    node: etree._Element | None = None,
    path: str = "",
    line: int | None = None,
    value: str | None = None,
    **params: Any,
) -> Finding:
    """Build a finding, rendering the message template in ``lang``."""
    if node is not None:
        path = path or node.getroottree().getpath(node)
        line = line if line is not None else node.sourceline
    template = info.fr if lang == "fr" else info.en
    shown = dict(params)
    if value is not None:
        shown.setdefault("value", value)
    return Finding(
        code=code,
        severity=info.severity,
        layer=info.layer,
        message=template.format_map(_SafeDict(shown)),
        source=info.source,
        path=path,
        line=line,
        value=value,
        inferred=info.inferred,
        params=params,
    )


class Document:
    """A parsed TEIF invoice with a few navigation helpers."""

    def __init__(self, tree: etree._ElementTree, lang: str = "fr") -> None:
        self.tree = tree
        self.root = tree.getroot()
        self.lang = lang

    def xpath(self, expr: str, node: etree._Element | None = None) -> list[Any]:
        return (node if node is not None else self.root).xpath(expr, namespaces=NS)

    def first(self, expr: str, node: etree._Element | None = None) -> Any | None:
        found = self.xpath(expr, node)
        return found[0] if found else None

    @property
    def signed(self) -> bool:
        return bool(self.xpath("//ds:Signature"))

    @staticmethod
    def text(node: etree._Element | None) -> str:
        return (node.text or "").strip() if node is not None else ""

    def finding(self, code: str, info: RuleInfo, node: etree._Element | None = None, **params: Any) -> Finding:
        return make_finding(code, info, lang=self.lang, node=node, **params)
