# Atlas PC Audit

A small, dependency-free, read-only resource check for Windows and Linux. It reports logical CPU count, RAM capacity and available RAM, and capacity of a selected filesystem. It does not collect usernames, hostnames, serial numbers, IP addresses, software inventories, credentials or directory names. No network calls, installation, elevation, or system changes are required.

## Quick start

Python 3.10 or newer:

```sh
python audit.py
python audit.py --json
python audit.py --path .
python -m unittest discover -s tests -v
```

The thresholds (75% warning, 90% critical) are informational heuristics, not a diagnosis. Disk usage is filesystem occupancy, not disk health. Memory is system-wide; container limits may differ. Unsupported platforms report unknown memory. Review output before sharing it. The Windows implementation is not yet tested on physical Windows hardware.

## Español

Auditoría de recursos de solo lectura, sin dependencias externas. Muestra CPU lógica, memoria y espacio de un sistema de archivos. No recopila nombres de usuario, identificadores, direcciones IP ni credenciales. No instala ni modifica configuraciones. Los avisos son orientativos; no comprueban la salud física del disco. Ejecuta `python audit.py --json` para obtener un informe JSON.

## Contributing

Report reproducible issues without personal identifiers or full system logs. Include the operating system family, Python version and a minimal example. Tests are run with `python -m unittest discover -s tests -v`. No new dependencies without justification.

## License

MIT. See LICENSE.
