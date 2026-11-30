#!/usr/bin/env python3
"""RIS installer module entry point: ``python -m installer [args]``.

Delegates to ``installer.ris.main`` (the single CLI entry). MO-INSTALLER-PLAN-
METADATA-CONSOLIDATION-01: the previous call to a non-existent
``RISInstaller.main`` made the module exit 0 without doing anything.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from installer.ris import main

if __name__ == "__main__":
    sys.exit(main())
