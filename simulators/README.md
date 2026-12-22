# `simulators` — IoT & Corridor Telemetry Simulator

Implemented **Stage 5**: Reproducible Bihar → Patna corridor waypoints (`corridors.py`), telemetry generator (`reefer_sim.py`), and CLI runner (`cli.py`) supporting `normal`, `gradual_drift`, `reefer_fault`, and `traffic_delay` scenarios.

## Examples
```bash
python -m simulators.cli --mode jsonl --steps 6 --scenario reefer_fault
python -m simulators.cli --mode http --shipment-id <ID> --token <JWT>
python -m simulators.cli --mode mqtt --mqtt-host localhost --mqtt-port 1883
```
*(Optional MQTT mode requires `pip install "./backend[iot]"`.)*
