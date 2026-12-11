# Smart Facility, Physical Security & AV Telemetry Hub

Web dashboard simulasi perangkat lunak (*software simulation*) untuk menguji pemantauan telemetri sintetis dan remediasi otomatis pada jaringan akses, keamanan fisik, pendinginan ruang server, serta ruang rapat enterprise. Seluruh data dihasilkan oleh `FacilityTelemetryEngine` di `simulator.py` tanpa memerlukan perangkat keras asli.

## Cakupan Perangkat Simulasi
- **Cisco Meraki MS225-48FP & MR46:** pemantauan beban PoE, segmentasi VLAN (`20` CCTV, `30` AccessDoor, `40` AV), dan aksi *PoE port bounce*.
- **CCTV Hikvision:** status *stream* RTSP, FPS, dan bendera *tampering* yang terkorelasi dengan insiden pintu.
- **AccessDoor Solution:** deteksi pintu dibuka paksa serta *remote lockdown*.
- **AC Portable Gree Server:** pemantauan suhu/kelembapan *intake* rak dan perpindahan otomatis ke mode `TURBO_FAILSAFE` pada suhu >= 27.0 °C.
- **HP Poly, Huawei IdeaHub S2, & TV Miracast:** pemantauan *jitter* jaringan dan pemulihan jarak jauh lewat *cycle* PoE.
- **Audit Trail SHA-256:** rantai log *hash-chained* untuk setiap kejadian dan tindakan operator.

## Menjalankan Secara Lokal

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py