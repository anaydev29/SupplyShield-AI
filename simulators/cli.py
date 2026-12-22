"""CLI runner for emitting synthetic Bihar -> Patna telemetry via JSONL, HTTP, or MQTT."""

import argparse
import json
import sys
import urllib.request

from simulators.reefer_sim import generate_telemetry_frames


def _publish_http(base_url: str, shipment_id: str, token: str, frames: list[dict]) -> None:
    url = f"{base_url.rstrip('/')}/api/v1/shipments/{shipment_id}/telemetry"
    for frame in frames:
        req = urllib.request.Request(
            url,
            data=json.dumps(frame).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(
                f"HTTP {resp.status}: temp={frame['temperature_c']}C "
                f"fault={frame['reefer_fault']}"
            )


def _publish_mqtt(host: str, port: int, topic: str, frames: list[dict]) -> None:
    try:
        import paho.mqtt.publish as publish
    except ImportError as exc:
        print(
            "paho-mqtt is not installed. Run: pip install './backend[iot]'",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc

    for frame in frames:
        publish.single(topic, payload=json.dumps(frame), hostname=host, port=port)
        print(f"MQTT -> {topic}: temp={frame['temperature_c']}C fault={frame['reefer_fault']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="SupplyShield AI synthetic reefer simulator")
    parser.add_argument(
        "--scenario",
        choices=["normal", "gradual_drift", "reefer_fault", "traffic_delay"],
        default="reefer_fault",
    )
    parser.add_argument("--steps", type=int, default=12)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--mode", choices=["jsonl", "http", "mqtt"], default="jsonl")
    parser.add_argument("--api-url", default="http://127.0.0.1:8000")
    parser.add_argument("--shipment-id", default="")
    parser.add_argument("--token", default="")
    parser.add_argument("--mqtt-host", default="localhost")
    parser.add_argument("--mqtt-port", type=int, default=1883)
    parser.add_argument("--mqtt-topic", default="supplyshield/telemetry/SHP-1042")
    args = parser.parse_args()

    frames = generate_telemetry_frames(
        steps=args.steps,
        scenario=args.scenario,
        seed=args.seed,
    )

    if args.mode == "jsonl":
        for frame in frames:
            print(json.dumps(frame))
    elif args.mode == "http":
        if not args.shipment_id or not args.token:
            parser.error("--shipment-id and --token are required for --mode http")
        _publish_http(args.api_url, args.shipment_id, args.token, frames)
    elif args.mode == "mqtt":
        _publish_mqtt(args.mqtt_host, args.mqtt_port, args.mqtt_topic, frames)


if __name__ == "__main__":
    main()
