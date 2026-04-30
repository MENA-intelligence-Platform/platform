"""Tests for DDI XML parser."""

from data_pipeline.nada.ddi_parser import VariableSchema, parse_ddi

_MINIMAL_DDI = b"""<?xml version="1.0" encoding="UTF-8"?>
<codeBook xmlns="ddi:codebook:2_5">
  <dataDscr>
    <var name="hh_income" type="numeric">
      <labl>Household income (annual)</labl>
      <universe>All households</universe>
      <catgry><catValu>1</catValu><labl>Low</labl></catgry>
      <catgry><catValu>2</catValu><labl>High</labl></catgry>
      <sumStat type="mean">5000.5</sumStat>
      <sumStat type="stdev">1200.0</sumStat>
    </var>
    <var name="region" type="character">
      <labl>Region of residence</labl>
    </var>
    <var name="weight" type="numeric">
      <labl>Household weight</labl>
      <sumStat type="mean">1.0</sumStat>
    </var>
  </dataDscr>
</codeBook>
"""

_EMPTY_DDI = b"""<?xml version="1.0" encoding="UTF-8"?>
<codeBook xmlns="ddi:codebook:2_5">
  <dataDscr></dataDscr>
</codeBook>
"""

_NO_NAMESPACE_DDI = b"""<?xml version="1.0"?>
<codeBook>
  <dataDscr>
    <var name="age" type="numeric">
      <labl>Age of respondent</labl>
      <universe>Working age population</universe>
    </var>
  </dataDscr>
</codeBook>
"""


def test_parse_returns_correct_count():
    result = parse_ddi(_MINIMAL_DDI)
    assert len(result) == 3


def test_parse_variable_names():
    result = parse_ddi(_MINIMAL_DDI)
    names = [v.name for v in result]
    assert "hh_income" in names
    assert "region" in names
    assert "weight" in names


def test_parse_label_extracted():
    result = parse_ddi(_MINIMAL_DDI)
    income = next(v for v in result if v.name == "hh_income")
    assert income.label == "Household income (annual)"


def test_parse_universe_extracted():
    result = parse_ddi(_MINIMAL_DDI)
    income = next(v for v in result if v.name == "hh_income")
    assert income.universe == "All households"


def test_parse_var_type():
    result = parse_ddi(_MINIMAL_DDI)
    income = next(v for v in result if v.name == "hh_income")
    region = next(v for v in result if v.name == "region")
    assert income.var_type == "numeric"
    assert region.var_type == "character"


def test_parse_value_labels():
    result = parse_ddi(_MINIMAL_DDI)
    income = next(v for v in result if v.name == "hh_income")
    assert income.value_labels == {"1": "Low", "2": "High"}


def test_parse_summary_stats():
    result = parse_ddi(_MINIMAL_DDI)
    income = next(v for v in result if v.name == "hh_income")
    assert income.summary_stats["mean"] == 5000.5
    assert income.summary_stats["stdev"] == 1200.0


def test_parse_empty_dataDscr():
    result = parse_ddi(_EMPTY_DDI)
    assert result == []


def test_parse_no_namespace():
    result = parse_ddi(_NO_NAMESPACE_DDI)
    assert len(result) == 1
    assert result[0].name == "age"
    assert result[0].label == "Age of respondent"


def test_variable_schema_dataclass():
    v = VariableSchema(name="x", label="X var", var_type="numeric", universe=None)
    assert v.name == "x"
    assert v.value_labels == {}
    assert v.summary_stats == {}
