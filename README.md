<div align="center">

# Smart Facility, Physical Security & AV Telemetry Hub

**Konsol web multi-halaman bergaya NOC/SOC untuk simulasi telemetri jaringan akses PoE, keamanan fisik, pendinginan ruang server, dan ruang rapat enterprise.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0%2B-000000?style=for-the-badge&logo=flask&logoColor=white)
![Architecture](https://img.shields.io/badge/Mode-Software%20Simulation-0EA5E9?style=for-the-badge)
![Audit](https://img.shields.io/badge/Ledger-SHA--256%20Hash%20Chain-22C55E?style=for-the-badge)

</div>

---

> **Catatan Simulasi:** Seluruh telemetri perangkat dihasilkan secara sintetis oleh `FacilityTelemetryEngine` di `simulator.py` tanpa perangkat keras fisik. Lapisan data dipisahkan dari server web (`app.py`) agar mudah dihubungkan ke REST API Meraki Dashboard, RTSP/ONVIF Hikvision, atau SNMP pada lingkungan produksi.

## Arsitektur Alur Data

```text
+-------------------------------------------------------------------+
|               Browser Client (Polling Tiap 3 Detik)               |
|  /  Ringkasan  |  /network  |  /security  |  /av  |  /audit       |
+---------------------------------+---------------------------------+
                                  | HTTP / JSON API
+---------------------------------v---------------------------------+
|                     Flask Web Server (app.py)                     |
|   GET /api/telemetry   |   POST /api/fault/<scenario>             |
|   POST /api/meraki/poe-bounce  |  POST /api/meraki/port-toggle    |
+---------------------------------+---------------------------------+
                                  |
+---------------------------------v---------------------------------+
|             FacilityTelemetryEngine (simulator.py)                |
|  • Cisco Meraki MS225-48FP (370W PoE) & MR46                      |
|  • Hikvision NVR/IP Cam (VLAN 20) & AccessDoor Solution (VLAN 30) |
|  • AC Portable Gree Server (Auto TURBO_FAILSAFE >= 27.0 °C)       |
|  • HP Poly, Huawei IdeaHub S2, TV Miracast (VLAN 40)              |
|  • Hash-Chained Audit Ledger (SHA-256 + verify_chain())           |
+-------------------------------------------------------------------+
```

## Modul Halaman Dashboard

| Rute | Halaman | Fungsi Utama |
| :--- | :--- | :--- |
| `/` | **Ringkasan** | KPI beban PoE, suhu *intake* rak, status pintu/kamera, status validasi audit, dan grafik tren SVG *real-time* |
| `/network` | **Meraki & PoE** | Matriks port `Cisco-Meraki-MS225-48FP` & uplink `MR46` dengan kontrol *shutdown/enable* per port |
| `/security` | **CCTV & AccessDoor** | Status aliran RTSP, FPS, bitrate, sisa HDD NVR, deteksi *tamper*, dan riwayat akses kartu |
| `/av` | **Ruang Rapat & AV** | Pemantauan *jitter*, *packet loss*, versi firmware, dan aksi *PoE port bounce* jarak jauh |
| `/audit` | **Audit SHA-256** | Ledger log berantai (`prev_hash` → `hash`) dengan verifikasi integritas kriptografis otomatis |

## Pemetaan Port & Segmentasi VLAN

| Port | VLAN | Perangkat | Link | Daya PoE |
| :--- | :---: | :--- | :---: | :---: |
| `Gi1/0/1` | `20` | `Hikvision-Cam-ServerRack` | `1G-FDX` | `12.0 W` |
| `Gi1/0/2` | `20` | `Hikvision-Cam-MainDoor` | `1G-FDX` | `12.0 W` |
| `Gi1/0/3` | `30` | `AccessDoor-Solution-MainRack` | `100M-FDX` | `9.5 W` |
| `Gi1/0/4` | `40` | `HP-Poly-Studio-Boardroom` | `1G-FDX` | `28.0 W` |
| `Gi1/0/5` | `40` | `Huawei-IdeaHub-S2-Exec` | `2.5G-FDX` | `28.0 W` |
| `Gi1/0/6` | `40` | `TV-Miracast-Lobby` | `1G-FDX` | `18.5 W` |
| `Gi1/0/47` | `1` | `Cisco-Meraki-MR46` | `2.5G-FDX` | `21.0 W` |
| `Gi1/0/48` | `1` | `Uplink-Core-Trunk` | `10G-SFP+` | `0.0 W` |

## REST API Endpoints

| Method | Endpoint | Deskripsi |
| :--- | :--- | :--- |
| `GET` | `/api/telemetry` | Mengambil snapshot telemetri terbaru, deret waktu, status rantai hash, dan 20 log terakhir |
| `POST` | `/api/fault/thermal_spike` | Memicu lonjakan suhu rak ke `28.4 °C` dan mengaktifkan `TURBO_FAILSAFE` pada unit Gree |
| `POST` | `/api/fault/door_forced` | Mensimulasikan pintu dibuka paksa dan menandai `Hikvision-Cam-MainDoor` sebagai `TAMPER` |
| `POST` | `/api/fault/lockdown` | Mengunci kembali pintu akses dan membersihkan seluruh bendera *tamper* kamera |
| `POST` | `/api/meraki/poe-bounce` | Melakukan *cycle* daya PoE pada endpoint ruang rapat (`{"target": "<nama_perangkat>"}`) |
| `POST` | `/api/meraki/port-toggle` | Mengubah status administratif port switch (`{"port": "Gi1/0/4"}`) |

## Struktur Proyek

```text
smart-facility-av-telemetry-hub/
├── app.py
├── simulator.py
├── requirements.txt
├── .gitignore
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── network.html
│   ├── security.html
│   ├── av.html
│   └── audit.html
└── README.md
```

## Menjalankan Secara Lokal

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Buka `http://127.0.0.1:5050` di browser.
