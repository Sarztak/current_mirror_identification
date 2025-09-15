from CircuitSchematicImageInterpreter.SPICE import createNetList
from CircuitSchematicImageInterpreter.io import importImage, exportComponent
from CircuitSchematicImageInterpreter.actions import wireScanHough, objectDetection, junctionDetection
from CircuitSchematicImageInterpreter.ocr import OCRComponents
from pathlib import Path

img_path = Path("./example circuit.jpg")

image = importImage(img_path)

breakpoint()