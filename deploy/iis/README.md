# IIS hosting (IP + port)

Same approach as **HOME Rent** (`C:\apps\HomeRent\HomeRentPackageGeneration\deploy\iis`).

## One-time

1. `scripts\setup-vm.bat`
2. **Administrator:** `deploy\iis\CONFIGURE-IIS.bat` (edit `BIND_IP` / `PORT` inside the file if needed)

Users open: `http://10.242.226.22:9095/` (include the port).

## Notes

- Site physical path is **`backend\`** with generated **`backend\web.config`** (HttpPlatformHandler).
- Writable cache/temp: **`backend\appdata`** via `LOCALAPPDATA` / `TEMP` in `web.config` (not `systemprofile`).
- Bundled masters under `backend\tool_logic` (no SharePoint required on the server).
- App pool **RdIncomeLimit**, single worker (`maxProcesses=1`).