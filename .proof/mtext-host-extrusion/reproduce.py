# Copyright (c) 2026
# License: MIT License
"""Replace embedded MTEXT and compare the ordinary ATTRIB placement."""

from io import StringIO
import json
import sys

import ezdxf


doc = ezdxf.readfile(sys.argv[1])
insert = doc.modelspace().query("INSERT")[0]
attrib = insert.get_attrib("NAME")
assert attrib is not None
mtext = doc.modelspace().query("MTEXT")[0]
expected = mtext.dxf.insert
previous_normal = attrib.dxf.extrusion
attrib.set_mtext(mtext)
actual = attrib.ocs().to_wcs(attrib.dxf.align_point)
stream = StringIO()
doc.write(stream)
reloaded = ezdxf.read(StringIO(stream.getvalue()))
reloaded_attrib = reloaded.modelspace().query("INSERT")[0].get_attrib("NAME")
assert reloaded_attrib is not None
round_trip = reloaded_attrib.ocs().to_wcs(reloaded_attrib.dxf.align_point)
print(json.dumps({"DXF_version": doc.dxfversion, "previous_normal": list(previous_normal),
                  "replacement_normal": list(mtext.dxf.extrusion),
                  "host_normal": list(attrib.dxf.extrusion), "expected_WCS": list(expected),
                  "actual_WCS": list(actual), "round_trip_WCS": list(round_trip)}))
assert actual.isclose(expected), "The ordinary ATTRIB retains the old coordinate system."
assert round_trip.isclose(expected), "The exported ATTRIB has the wrong placement."
