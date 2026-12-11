from flask import Flask, jsonify, render_template, request
from simulator import FacilityTelemetryEngine

app = Flask(__name__)
engine = FacilityTelemetryEngine()


@app.route("/")
def overview():
    return render_template("index.html", page="overview", title="Ringkasan Fasilitas")


@app.route("/network")
def network():
    return render_template("network.html", page="network", title="Cisco Meraki & PoE")


@app.route("/security")
def security():
    return render_template("security.html", page="security", title="CCTV & AccessDoor")


@app.route("/av")
def av():
    return render_template("av.html", page="av", title="Ruang Rapat & AV")


@app.route("/audit")
def audit():
    return render_template("audit.html", page="audit", title="Audit SHA-256")


@app.route("/api/telemetry")
def telemetry():
    return jsonify(engine.step())


@app.route("/api/fault/<scenario>", methods=["POST"])
def trigger_fault(scenario: str):
    try:
        return jsonify({"ok": True, "event": engine.inject_fault(scenario)})
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.route("/api/meraki/poe-bounce", methods=["POST"])
def poe_bounce():
    target = (request.get_json(silent=True) or {}).get("target", "")
    try:
        return jsonify({"ok": True, "event": engine.cycle_meraki_poe(target)})
    except KeyError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 404


@app.route("/api/meraki/port-toggle", methods=["POST"])
def port_toggle():
    port_id = (request.get_json(silent=True) or {}).get("port", "")
    try:
        return jsonify({"ok": True, "event": engine.toggle_port(port_id)})
    except KeyError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=True)