# Optional Runtime Integrations

A host with authorized local source access may call
`adapters/context/native.py` to prepare a bounded, source-linked pack for
the already selected slice. These retrieved references are not authority,
complete coverage or a second specialist workflow.

If the host has explicitly authorized private local persistence and SQLite is
available, `adapters/delivery/checkpoints.py` may persist and read
execution metadata and uncertain external effects. A restored checkpoint
**never grants execution** or approval: reconcile current Git/source versions,
authorization, independent evidence and real external effects before any
further mutation. Do not replay an unknown external effect. If unavailable,
report that durable resumption is unavailable and continue the native
procedural workflow only where safe.
