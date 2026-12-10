This example reproduces a shared XRECORD reference after a public cross-document load.

The base is `306aac281dce8035f0b78073b4e3e075e91a91bb`. Two factory-created LINE entities own an XRECORD and a soft-owned DICTIONARY through group-code 360 app-data pointers. The dictionary refers to the same XRECORD. The target contains ten LINE entities before the load, so the source and target record handles differ.

The same `source.dxf` and script were used for both runs. The only production change is `data[key] = entity_copy` in `Dictionary.map_resources()`.

| File | Content |
| --- | --- |
| `reproduce.py` | Creates or reads the source, calls `xref.load_modelspace()`, and reports identity and write/read results. |
| `source.dxf` | The two LINE entities and shared metadata. |
| `original-target.dxf` | The target exported with the base implementation. |
| `fixed-target.dxf` | The target exported with the mapped reference correction. |

With ezdxf installed, run this command from this directory:

```console
python reproduce.py target.dxf
```

| Observation | Base | Corrected |
| --- | --- | --- |
| Source XRECORD handle | `31` | `31` |
| Copied XRECORD handle | `39` | `39` |
| Shared dictionary entry handle | `31` | `39` |
| Entry is the copied target record | `false` | `true` |
| Restored reference type | `LINE` | `XRECORD` |
| Restored entry is the shared target record | `false` | `true` |

The source record stays alive in its source document. Each run uses the complete package and makes zero network connections. No rendering is needed.

Validation used Python 3.12.10, ezdxf 1.4.6b1, NumPy 2.2.6, pyparsing 3.3.3, and fonttools 4.69.1. The package uses its official Python implementation because the optional Cython extensions are not installed. The same six selected metadata tests produce 3 failures and 3 passes on the base, then 6 passes with the correction. They use `--noconftest` to avoid the unrelated global font-cache fixture. Package mypy checks 342 source files successfully, and Black accepts both changed files.
