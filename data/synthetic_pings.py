import argparse
import os
import random
from datetime import datetime, timedelta
import pandas as pd

def generate_commuter_pings(num_devices, pings_per_device, output_path):
    pings = []
    base_lat, base_lon = 18.5204, 73.8567  # Urban center baseline

    print(f"Generating {num_devices * pings_per_device} pings for {num_devices} devices...")

    for device_id in range(1, num_devices + 1):
        lat = base_lat + random.uniform(-0.05, 0.05)
        lon = base_lon + random.uniform(-0.05, 0.05)
        time_cursor = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)

        for _ in range(pings_per_device):
            lat += random.uniform(-0.001, 0.001)
            lon += random.uniform(-0.001, 0.001)
            time_cursor += timedelta(minutes=random.randint(2, 5))

            pings.append({
                "DeviceID": f"DEV_{device_id:04d}",
                "Lat": round(lat, 6),
                "Long": round(lon, 6),
                "Timestamp": time_cursor.isoformat()
            })

    df = pd.DataFrame(pings)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_parquet(output_path, engine="pyarrow", index=False)
    print(f"Exported dataset to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic mobile device pings.")
    parser.add_argument("--devices", type=int, default=200, help="Number of devices")
    parser.add_argument("--pings", type=int, default=100, help="Pings per device")
    parser.add_argument("--output", type=str, default="output/raw_pings.parquet", help="Output Parquet path")
    args = parser.parse_args()

    generate_commuter_pings(args.devices, args.pings, args.output)