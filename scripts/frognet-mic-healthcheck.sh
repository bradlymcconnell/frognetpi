#!/usr/bin/env bash
# ==============================================================================
# FrogNet-Pi USB Microphone Health Check & Home Assistant Webhook Notifier
# ==============================================================================
set -uo pipefail

STATE_DIR="/var/lib/avian-visitors"
STATE_FILE="${STATE_DIR}/mic-health.state"
HA_HOST="${FROGNET_HA_URL:-http://homeassistant.local:8123}"
COOLDOWN_SEC=43200
HOST_IP="$(hostname -I | awk '{print $1}')"

mkdir -p "${STATE_DIR}"
prev_state="UNKNOWN"
prev_ts=0
if [[ -f "${STATE_FILE}" ]]; then
  read -r prev_state prev_ts < "${STATE_FILE}" || true
fi
now_ts=$(date +%s)

check_mic() {
  if ! arecord -l 2>/dev/null | grep -q '^card '; then
    return 1
  fi
  return 0
}

check_audio_nonzero() {
  /home/frognet/BirdNET-Pi/birdnet/bin/python3 - << 'PYEOF' 2>/dev/null
import glob, wave, struct, sys
files = sorted(glob.glob('/home/frognet/BirdSongs/StreamData/*.wav'))
if not files:
    sys.exit(0)
latest = files[-1]
try:
    with wave.open(latest, 'rb') as w:
        frames = w.readframes(min(w.getnframes(), 48000))
        samples = struct.unpack('<' + 'h' * (len(frames) // 2), frames)
        peak = max((abs(s) for s in samples), default=0)
        sys.exit(0 if peak > 0 else 2)
except Exception:
    sys.exit(0)
PYEOF
}

# Only attempt a one-time USB hub rebind when transitioning from ONLINE -> OFFLINE
if ! check_mic && [[ "${prev_state}" != "OFFLINE" ]]; then
  logger -t frognet-mic-healthcheck "USB microphone missing from arecord -l; attempting one-time xhci_hcd rebind..."
  if [[ -e /sys/bus/pci/drivers/xhci_hcd/unbind ]]; then
    echo '0000:01:00.0' > /sys/bus/pci/drivers/xhci_hcd/unbind 2>/dev/null || true
    sleep 2
    echo '0000:01:00.0' > /sys/bus/pci/drivers/xhci_hcd/bind 2>/dev/null || true
    sleep 4
  fi
fi

if check_mic; then
  amixer -c FrogMic sset Mic unmute 100% cap >/dev/null 2>&1 || amixer -c 1 sset Mic unmute 100% cap >/dev/null 2>&1 || true
  if ! check_audio_nonzero; then
    logger -t frognet-mic-healthcheck "USB mic present but latest StreamData WAV is silent; restarting birdnet_recording.service..."
    systemctl restart birdnet_recording.service || true
    sleep 2
  fi
  if [[ "${prev_state}" == "OFFLINE" ]]; then
    echo "ONLINE ${now_ts}" > "${STATE_FILE}"
    msg="FrogNET-Pi USB microphone (FrogMic) is back online on ${HOST_IP} and recording normally."
    curl -fsS -m 10 -X POST -H 'Content-Type: application/json' \
      -d "{\"status\":\"recovered\",\"message\":\"${msg}\"}" \
      "${HA_HOST}/api/webhook/frognetpi_mic_recovered" >/dev/null 2>&1 || true
    logger -t frognet-mic-healthcheck "Sent recovery webhook to Home Assistant."
  else
    echo "ONLINE ${now_ts}" > "${STATE_FILE}"
  fi
else
  elapsed=$(( now_ts - prev_ts ))
  if [[ "${prev_state}" != "OFFLINE" || ${elapsed} -ge ${COOLDOWN_SEC} ]]; then
    echo "OFFLINE ${now_ts}" > "${STATE_FILE}"
    last_usb_err=$(dmesg -T | grep -iE 'usb 1-1.*(error|unable)' | tail -n 1 | sed 's/"/\\"/g')
    msg="USB microphone (FrogMic) is offline on frognetpi (${HOST_IP}) and auto-reset failed. Please unplug the USB mic for 5s and plug it back in. Last kernel event: ${last_usb_err:-none}"
    curl -fsS -m 10 -X POST -H 'Content-Type: application/json' \
      -d "{\"status\":\"offline\",\"message\":\"${msg}\"}" \
      "${HA_HOST}/api/webhook/frognetpi_mic_offline" >/dev/null 2>&1 || true
    logger -t frognet-mic-healthcheck "Sent offline alert webhook to Home Assistant."
  fi
fi
