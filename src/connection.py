"""Placeholder for a future database source.

The pipeline currently reads from two Excel workbooks that are exported by
hand from the plant management system. This module is where the connection to
that system would live if the export is ever replaced by a direct query --
most likely a SQL Server connection, since that is where the delivery records
originate.

Deliberately empty: nothing imports it yet. It is kept as a named seam so the
intended extension point is visible in the repository layout rather than only
in the README. The rest of the pipeline is already shaped for it -- the
transformation steps in `src/transform.py` take DataFrames and never touch the
filesystem, so swapping the source means changing only how the first DataFrame
is produced.
"""
