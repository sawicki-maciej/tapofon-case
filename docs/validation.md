# Physical test log

No measurements yet. The shells and the ring were printed and were being put together
on 2026-12-24, with double-sided tape for the ring and the reader, see
[issue 2](https://github.com/sawicki-maciej/tapofon-case/issues/2).

Start one entry for each build. Attach photos only after checking the frame and
removing location, device and author metadata. Report repeatable failures in
Issues without addresses, UIDs, logins or credentials.

## Record for a new build

- Date, repository commit, part numbers and revisions, print set, export checksum
- Printer, nozzle, filament type, layer height, perimeters, infill, support, shrinkage compensation
- Actual Pi case and display dimensions, cable plug depth, header height, card thickness with cover
- Dry fit of the ring, turning, pressing, card insertion, connector fit and joint play
- Clearance at the fan, intake and exhaust, screw access and cable exit
- NFC reads out of ten for each covered card, with the case open and closed
- Playback duration, ambient and peak CPU temperature, throttling evidence and fan noise
- Wi-Fi and Bluetooth stability, dropouts, speaker reconnection, results after reboot
- Failed step, expected result, observed result and smallest proposed correction

For the temperature check, first identify the CPU zone on the running image.

```sh
for zone in /sys/class/thermal/thermal_zone*; do
  printf '%s ' "$zone"
  cat "$zone/type" "$zone/temp"
done
journalctl -k -b | grep -Ei 'throttl|overheat|under.?voltage'
```

Temperatures in these sysfs files use thousandths of a degree Celsius.
Sample during playback and indexing. A single reading after stopping playback
can miss a peak. Absence of a log message alone cannot prove that the CPU ran
at full frequency. Record missing telemetry as unknown.
