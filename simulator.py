import hashlib
import json
import random
from datetime import datetime, timezone


class FacilityTelemetryEngine:
    def __init__(self) -> None:
        self.rack_temp_c = 21.8
        self.humidity_pct = 48.0
        self.gree_compressor_mode = "COOLING_NORMAL"
        self.door_locked = True
        self.poe_budget_watts = 370
        self.ports = [
            {"port": "Gi1/0/1", "vlan": 20, "device": "Hikvision-Cam-ServerRack", "watts": 12.0, "link": "1G-FDX", "enabled": True},
            {"port": "Gi1/0/2", "vlan": 20, "device": "Hikvision-Cam-MainDoor", "watts": 12.0, "link": "1G-FDX", "enabled": True},
            {"port": "Gi1/0/3", "vlan": 30, "device": "AccessDoor-Solution-MainRack", "watts": 9.5, "link": "100M-FDX", "enabled": True},
            {"port": "Gi1/0/4", "vlan": 40, "device": "HP-Poly-Studio-Boardroom", "watts": 28.0, "link": "1G-FDX", "enabled": True},
            {"port": "Gi1/0/5", "vlan": 40, "device": "Huawei-IdeaHub-S2-Exec", "watts": 28.0, "link": "2.5G-FDX", "enabled": True},
            {"port": "Gi1/0/6", "vlan": 40, "device": "TV-Miracast-Lobby", "watts": 18.5, "link": "1G-FDX", "enabled": True},
            {"port": "Gi1/0/47", "vlan": 1, "device": "Cisco-Meraki-MR46", "watts": 21.0, "link": "2.5G-FDX", "enabled": True},
            {"port": "Gi1/0/48", "vlan": 1, "device": "Uplink-Core-Trunk", "watts": 0.0, "link": "10G-SFP+", "enabled": True},
        ]
        self.av_endpoints = {
            "HP-Poly-Studio-Boardroom": {"vlan": 40, "status": "READY", "jitter_ms": 4.2, "loss_pct": 0.0, "fw": "4.2.1", "room": "Boardroom Lt. 3"},
            "Huawei-IdeaHub-S2-Exec": {"vlan": 40, "status": "IN_CALL", "jitter_ms": 6.8, "loss_pct": 0.1, "fw": "24.0.1", "room": "Ruang Direksi"},
            "TV-Miracast-Lobby": {"vlan": 40, "status": "IDLE", "jitter_ms": 3.1, "loss_pct": 0.0, "fw": "1.9.4", "room": "Lobby Utama"},
        }
        self.cameras = {
            "Hikvision-Cam-ServerRack": {"vlan": 20, "rtsp": "ONLINE", "fps": 25, "bitrate_kbps": 4096, "hdd_free_pct": 68, "tamper": False},
            "Hikvision-Cam-MainDoor": {"vlan": 20, "rtsp": "ONLINE", "fps": 25, "bitrate_kbps": 3840, "hdd_free_pct": 68, "tamper": False},
        }
        self.access_logs: list[dict] = [
            {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "badge": "EMP-1042", "holder": "Reza Putra", "door": "MainRack", "result": "GRANTED"},
        ]
        self.history: dict[str, list[float]] = {
            "temp": [21.4, 21.5, 21.7, 21.6, 21.8, 21.8],
            "poe": [129.0, 129.0, 129.0, 129.0, 129.0, 129.0],
        }
        self.audit_chain: list[dict] = []
        self._append_event("SYSTEM", "INFO", "Telemetry engine initialized")

    def _append_event(self, source: str, severity: str, message: str) -> dict:
        prev_hash = self.audit_chain[-1]["hash"] if self.audit_chain else "0" * 64
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": source,
            "severity": severity,
            "message": message,
            "prev_hash": prev_hash,
        }
        digest_input = json.dumps(entry, sort_keys=True).encode("utf-8")
        entry["hash"] = hashlib.sha256(digest_input).hexdigest()
        self.audit_chain.append(entry)
        self.audit_chain = self.audit_chain[-40:]
        return entry

    def verify_chain(self) -> dict:
        for idx, item in enumerate(self.audit_chain):
            expected_prev = self.audit_chain[idx - 1]["hash"] if idx > 0 else "0" * 64
            if idx > 0 and item["prev_hash"] != expected_prev:
                return {"valid": False, "checked": len(self.audit_chain), "broken_at": idx}
            payload = {k: item[k] for k in ("ts", "source", "severity", "message", "prev_hash")}
            recomputed = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
            if recomputed != item["hash"]:
                return {"valid": False, "checked": len(self.audit_chain), "broken_at": idx}
        return {"valid": True, "checked": len(self.audit_chain), "broken_at": None}

    def step(self) -> dict:
        delta = random.uniform(-0.35, 0.55)
        self.rack_temp_c = round(max(18.0, min(35.0, self.rack_temp_c + delta)), 1)
        self.humidity_pct = round(max(35.0, min(70.0, self.humidity_pct + random.uniform(-0.8, 0.8))), 1)

        if self.rack_temp_c >= 27.0 and self.gree_compressor_mode != "TURBO_FAILSAFE":
            self.gree_compressor_mode = "TURBO_FAILSAFE"
            self._append_event("AC-Portable-Gree-Server", "CRITICAL", f"Rack intake reached {self.rack_temp_c}C; switched Gree unit to TURBO_FAILSAFE")
        elif self.rack_temp_c <= 23.5 and self.gree_compressor_mode == "TURBO_FAILSAFE":
            self.gree_compressor_mode = "COOLING_NORMAL"
            self._append_event("AC-Portable-Gree-Server", "INFO", f"Rack intake stabilized at {self.rack_temp_c}C; restored COOLING_NORMAL")

        for ep in self.av_endpoints.values():
            ep["jitter_ms"] = round(max(1.5, min(42.0, ep["jitter_ms"] + random.uniform(-1.1, 1.3))), 1)
            ep["loss_pct"] = round(0.0 if ep["jitter_ms"] < 14 else min(4.5, (ep["jitter_ms"] - 12) * 0.15), 2)
            if ep["status"] == "REBOOTING":
                ep["status"] = "READY"

        poe_draw = round(sum(p["watts"] for p in self.ports if p["enabled"]), 1)
        self.history["temp"] = (self.history["temp"] + [self.rack_temp_c])[-24:]
        self.history["poe"] = (self.history["poe"] + [poe_draw])[-24:]

        return {
            "meraki": {
                "switch": "Cisco-Meraki-MS225-48FP",
                "ap": "Cisco-Meraki-MR46",
                "poe_draw_watts": poe_draw,
                "poe_budget_watts": self.poe_budget_watts,
                "vlans": [20, 30, 40],
                "ports": self.ports,
            },
            "environment": {
                "rack_temp_c": self.rack_temp_c,
                "humidity_pct": self.humidity_pct,
                "gree_mode": self.gree_compressor_mode,
            },
            "access_door": {
                "device": "AccessDoor-Solution-MainRack",
                "vlan": 30,
                "locked": self.door_locked,
                "logs": list(reversed(self.access_logs[-8:])),
            },
            "cameras": self.cameras,
            "av_endpoints": self.av_endpoints,
            "history": self.history,
            "chain_status": self.verify_chain(),
            "audit_chain": list(reversed(self.audit_chain[-20:])),
        }

    def inject_fault(self, scenario: str) -> dict:
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if scenario == "thermal_spike":
            self.rack_temp_c = 28.4
            self.gree_compressor_mode = "TURBO_FAILSAFE"
            return self._append_event("AC-Portable-Gree-Server", "CRITICAL", "Simulated thermal spike (28.4C) at server rack intake")
        if scenario == "door_forced":
            self.door_locked = False
            self.cameras["Hikvision-Cam-MainDoor"]["tamper"] = True
            self.access_logs.append({"ts": now, "badge": "UNKNOWN", "holder": "Unauthenticated", "door": "MainRack", "result": "FORCED"})
            return self._append_event("AccessDoor-Solution", "CRITICAL", "Door forced open without badge; flagged Hikvision-Cam-MainDoor for snapshot review")
        if scenario == "lockdown":
            self.door_locked = True
            for cam in self.cameras.values():
                cam["tamper"] = False
            self.access_logs.append({"ts": now, "badge": "SYSTEM", "holder": "Remote Operator", "door": "MainRack", "result": "LOCKED"})
            return self._append_event("AccessDoor-Solution", "INFO", "Remote lockdown engaged and Hikvision tamper flags cleared")
        raise ValueError(f"Unknown scenario: {scenario}")

    def cycle_meraki_poe(self, target: str) -> dict:
        if target not in self.av_endpoints:
            raise KeyError(f"Unknown endpoint: {target}")
        self.av_endpoints[target]["status"] = "REBOOTING"
        self.av_endpoints[target]["jitter_ms"] = 2.0
        self.av_endpoints[target]["loss_pct"] = 0.0
        return self._append_event("Cisco-Meraki-MS225-48FP", "WARNING", f"Executed PoE port bounce for {target} on VLAN 40")

    def toggle_port(self, port_id: str) -> dict:
        for port in self.ports:
            if port["port"] == port_id:
                port["enabled"] = not port["enabled"]
                state = "ENABLED" if port["enabled"] else "SHUTDOWN"
                return self._append_event("Cisco-Meraki-MS225-48FP", "WARNING", f"Port {port_id} ({port['device']}) set to {state}")
        raise KeyError(f"Unknown port: {port_id}")