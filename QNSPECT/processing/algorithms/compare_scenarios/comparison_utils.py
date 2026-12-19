import processing
from pathlib import Path

from qgis.core import QgsProcessingContext

from QNSPECT.processing.algorithms.qnspect_utils import perform_raster_math


def run_direct_and_percent_comparisons(
    scenario_dir_a: Path,
    scenario_dir_b: Path,
    output_dir: Path,
    name: str,  # ex: Lead Local
    feedback,
    context,
    outputs,
    load_outputs: bool,
):
    input_dict = {
        "band_a": 1,
        "band_b": 1,
        "input_a": str(scenario_dir_a / f"{name}.tif"),
        "input_b": str(scenario_dir_b / f"{name}.tif"),
    }
    _run_comparison_type(
        output_dir=output_dir,
        input_dict=input_dict,
        name=name,
        compare_type="Direct",
        expression="A - B",
        feedback=feedback,
        context=context,
        outputs=outputs,
        load_outputs=load_outputs,
    )
    _run_comparison_type(
        output_dir=output_dir,
        input_dict=input_dict,
        name=name,
        compare_type="Percent",
        expression="numpy.divide(100.0 * (A - B), B, out=numpy.full_like(B, -999999.0, dtype=numpy.float64), where=(B!=0))",  # returns NoData (-999999) where B == 0; example A = [[5,1]] and B = [[1,2]] -> [[400%,-50%]]
        feedback=feedback,
        context=context,
        outputs=outputs,
        load_outputs=load_outputs,
    )


def _run_comparison_type(
    output_dir: Path,
    input_dict: dict,
    name: str,  # ex: Lead Local
    compare_type: str,
    expression: str,
    feedback,
    context,
    outputs,
    load_outputs: bool,
):
    type_name = f"{name} {compare_type}"
    output = outputs[type_name] = perform_raster_math(
        exprs=expression,
        input_dict=input_dict,
        context=context,
        feedback=feedback,
        output=str(output_dir / f"{type_name}.tif"),
    )
    layer_name = f"{type_name} "
    if load_outputs:
        context.addLayerToLoadOnCompletion(
            output["OUTPUT"],
            QgsProcessingContext.LayerDetails(
                layer_name, context.project(), layer_name
            ),
        )
