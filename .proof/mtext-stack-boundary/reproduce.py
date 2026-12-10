# SPDX-License-Identifier: MIT
# Copyright (c) 2026 cowdedroyal

"""Show the MTEXT stack boundary with a small DXF or an in-memory document."""

import sys
from pathlib import Path

import ezdxf
from ezdxf.tools.text import MTextParser


def main() -> None:
    if len(sys.argv) > 1:
        document = ezdxf.readfile(Path(sys.argv[1]))
        entity = next(iter(document.modelspace().query("MTEXT")))
    else:
        document = ezdxf.new("R2010")
        entity = document.modelspace().add_mtext(r"\S1/\\;tail")
    print("Input:", repr(entity.text))
    print("Plain text:", repr(entity.plain_text(fast=False)))
    print("Tokens:", [(token.type.name, token.data) for token in MTextParser(entity.text)])


if __name__ == "__main__":
    main()
