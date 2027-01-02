"""Where the serializers put an arrow's label."""

import json
import xml.etree.ElementTree as ET

import build_diagram
import pytest


def _arrow(points, label="Query"):
    return {
        "kind": "arrow",
        "points": points,
        "color": "#1a1a1a",
        "start_head": False,
        "end_head": True,
        "label": label,
        "dashed": False,
    }


def _elements(points, label="Query"):
    return json.loads(build_diagram.to_excalidraw([_arrow(points, label)]))["elements"]


def _label_xy(points):
    arrow, text = _elements(points)
    assert (arrow["type"], text["type"], text["text"]) == ("arrow", "text", "Query")
    return text["x"], text["y"]


# "Query" is 33 px wide at font size 12, so a label centred on x=300 starts at 283.5.
@pytest.mark.parametrize(
    ("points", "expected"),
    [
        pytest.param([[100, 200], [500, 200]], (283.5, 182), id="left-to-right"),
        pytest.param([[500, 200], [100, 200]], (283.5, 182), id="right-to-left"),
        pytest.param([[300, 100], [300, 500]], (283.5, 282), id="top-to-bottom"),
        pytest.param([[300, 500], [300, 100]], (283.5, 282), id="bottom-to-top"),
        pytest.param([[100, 200], [500, 208]], (283.5, 186), id="slightly-off-axis"),
    ],
)
def test_straight_arrow_label_is_at_the_midpoint(points, expected):
    assert _label_xy(points) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("points", "expected"),
    [
        pytest.param(
            [[100, 200], [300, 200], [300, 400], [500, 400]], (283.5, 382), id="elbow-third-point"
        ),
        pytest.param(
            [[100, 200], [300, 120], [500, 200]], (283.5, 102), id="waypoint-second-point"
        ),
    ],
)
def test_bent_arrow_label_stays_on_its_point(points, expected):
    assert _label_xy(points) == pytest.approx(expected)


def test_arrow_without_label_has_no_text_element():
    assert [e["type"] for e in _elements([[100, 200], [500, 200]], label="")] == ["arrow"]


def test_drawio_straight_arrow_edge_is_unchanged():
    root = ET.fromstring(build_diagram.to_drawio([_arrow([[100, 200], [500, 200]])]))
    edges = root.findall(".//mxCell[@edge='1']")
    assert len(edges) == 1
    edge = edges[0]
    assert edge.get("value") == "Query"
    for name, expected in (("sourcePoint", (100, 200)), ("targetPoint", (500, 200))):
        points = edge.findall(f".//mxPoint[@as='{name}']")
        assert [(float(p.get("x")), float(p.get("y"))) for p in points] == [expected]
    assert edge.findall(".//Array/mxPoint") == []
