"""DDI XML parser — extracts variable schema from NADA metadata."""

from dataclasses import dataclass, field
from typing import Optional

from lxml import etree

_ElementType = etree._Element  # type: ignore[type-arg]


@dataclass
class VariableSchema:
    name: str
    label: Optional[str]
    var_type: str
    universe: Optional[str]
    value_labels: dict[str, str] = field(default_factory=dict)
    summary_stats: dict[str, float] = field(default_factory=dict)


_DDI_NS = {"ddi": "ddi:codebook:2_5"}


def _find(el: _ElementType, tag: str) -> Optional[_ElementType]:
    """Find child element by tag — tries namespaced first, then bare."""
    found = el.find(f"ddi:{tag}", _DDI_NS)
    if found is not None:
        return found
    return el.find(tag)


def _findall(el: _ElementType, tag: str) -> list[_ElementType]:
    """Findall — tries namespaced first, then bare."""
    results = el.findall(f"ddi:{tag}", _DDI_NS)
    if results:
        return results
    return el.findall(tag)


def parse_ddi(xml_bytes: bytes) -> list[VariableSchema]:
    """Parse a DDI 2.x XML document and return variable schemas."""
    root = etree.fromstring(xml_bytes)
    variables: list[VariableSchema] = []

    var_els = root.findall(".//ddi:var", _DDI_NS)
    if not var_els:
        var_els = root.findall(".//var")

    for var_el in var_els:
        name = var_el.get("name", "")
        if not name:
            continue

        label_el = _find(var_el, "labl")
        label = label_el.text.strip() if label_el is not None and label_el.text else None

        var_type = var_el.get("type", "numeric")

        universe_el = _find(var_el, "universe")
        universe = universe_el.text.strip() if universe_el is not None and universe_el.text else None

        value_labels: dict[str, str] = {}
        for catgry in _findall(var_el, "catgry"):
            catval_el = _find(catgry, "catValu")
            catlbl_el = _find(catgry, "labl")
            if catval_el is not None and catlbl_el is not None:
                value_labels[catval_el.text or ""] = catlbl_el.text or ""

        summary_stats: dict[str, float] = {}
        for sumstat in _findall(var_el, "sumStat"):
            stat_type = sumstat.get("type", "")
            try:
                summary_stats[stat_type] = float(sumstat.text or "0")
            except (ValueError, TypeError):
                pass

        variables.append(
            VariableSchema(
                name=name,
                label=label,
                var_type=var_type,
                universe=universe,
                value_labels=value_labels,
                summary_stats=summary_stats,
            )
        )

    return variables
