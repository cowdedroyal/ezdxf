# License: MIT License
"""Reproduce a shared XRECORD reference after a public cross-document transfer.

Run this script with ezdxf installed: python reproduce.py target.dxf
The script creates source.dxf once and reuses it for subsequent runs.
"""

import argparse
from io import StringIO
import json
from pathlib import Path

import ezdxf
from ezdxf import xref


def write_dxf(doc, path):
    stream = StringIO()
    doc.write(stream)
    path.write_text(stream.getvalue(), encoding="utf-8", newline="\n")


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("target", nargs="?", default="target.dxf")
args = parser.parse_args()
source_path = Path("source.dxf")
if not source_path.exists():
    source = ezdxf.new()
    owner = source.modelspace().add_line((0, 0), (1, 0), dxfattribs={"color": 1})
    referrer = source.modelspace().add_line((0, 1), (1, 1), dxfattribs={"color": 2})
    record = source.objects.add_xrecord(owner=owner.dxf.handle)
    record.extend([(1, "shared metadata")])
    owner.set_app_data("METADATA", [(360, record.dxf.handle)])
    references = source.objects.add_dictionary(
        owner=referrer.dxf.handle, hard_owned=False
    )
    references.add("SHARED", record)
    referrer.set_app_data("REFERENCES", [(360, references.dxf.handle)])
    write_dxf(source, source_path)

source = ezdxf.read(StringIO(source_path.read_text(encoding="utf-8")))
source_record = source.entitydb[
    source.modelspace()[0].get_app_data("METADATA")[0].value
]
target = ezdxf.new()
for row in range(10):
    target.modelspace().add_line((0, -1 - row), (1, -1 - row), dxfattribs={"color": 3})
xref.load_modelspace(source, target)
lines = {entity.dxf.color: entity for entity in target.modelspace()}
target_record = target.entitydb[lines[1].get_app_data("METADATA")[0].value]
references = target.entitydb[lines[2].get_app_data("REFERENCES")[0].value]
reference = references["SHARED"]
assert target_record.dxf.handle != source_record.dxf.handle
target_path = Path(args.target)
write_dxf(target, target_path)
restored = ezdxf.read(StringIO(target_path.read_text(encoding="utf-8")))
lines = {entity.dxf.color: entity for entity in restored.modelspace()}
restored_record = restored.entitydb[lines[1].get_app_data("METADATA")[0].value]
restored_references = restored.entitydb[lines[2].get_app_data("REFERENCES")[0].value]
restored_reference = restored_references["SHARED"]
print(
    json.dumps(
        {
            "source_record_handle": source_record.dxf.handle,
            "target_record_handle": target_record.dxf.handle,
            "reference_handle": reference.dxf.handle,
            "reference_is_target_record": reference is target_record,
            "reference_belongs_to_target": reference.doc is target,
            "source_record_preserved": source_record.doc is source
            and source_record.is_alive,
            "round_trip_reference_type": restored_reference.dxftype(),
            "round_trip_reference_is_target_record": restored_reference
            is restored_record,
        },
        indent=2,
    )
)
