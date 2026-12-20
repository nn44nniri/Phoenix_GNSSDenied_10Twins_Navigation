"""A Plotly default layout with bar defaults is not an actual graph."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/"scripts"))
import plotly.graph_objects as go
import plotly.io as pio
from online_reports.evidence_views import has_graph,actual_trace_types,boolean


def test_table_with_default_chart_templates_is_not_a_graph():
    content=pio.to_html(go.Figure(go.Table(header={"values":["x"]},cells={"values":[[1]]})),include_plotlyjs=False)
    assert actual_trace_types(content)==["table"]
    assert not has_graph(content)


def test_actual_bar_counts_as_data_graph():
    assert has_graph(pio.to_html(go.Figure(go.Bar(x=["DT1"],y=[3])),include_plotlyjs=False))


def test_missing_execution_flag_stays_unknown():
    assert boolean(None) is None and boolean(1) is None
    assert boolean(False)==0 and boolean(True)==1


def test_incomplete_mission_metrics_are_unknown_json_not_zero(tmp_path):
    import json
    from online_reports.provenance import write_json
    p=tmp_path/"metrics.json"
    write_json(p,{"goal_error_m":float("nan"),"nested":[float("inf"),1.25]})
    assert json.loads(p.read_text())=={"goal_error_m":None,"nested":[None,1.25]}
