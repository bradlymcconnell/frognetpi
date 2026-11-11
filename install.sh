#!/usr/bin/env bash
# ==============================================================================
# FrogNet-Pi Installer & Overlay Deployer
# https://github.com/bradlymcconnell/frognetpi
#
# Standalone acoustic frog & toad detection station for Raspberry Pi using
# BirdNET V2.4 (41 anuran species) + Fyvadio HY-MIC07 USB condenser microphone.
# ==============================================================================
set -euo pipefail

REPO_URL="${FROGNET_REPO_URL:-https://github.com/bradlymcconnell/frognetpi.git}"
TARGET_USER="${SUDO_USER:-$(whoami)}"
USER_HOME="$(eval echo "~${TARGET_USER}")"
BIRDNET_DIR="${USER_HOME}/BirdNET-Pi"
EXTRACTED_DIR="${USER_HOME}/BirdSongs/Extracted"
AVIAN_DIR="${BIRDNET_DIR}/avian"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "============================================================"
echo " 🐸 FrogNet-Pi Installer"
echo " Target user : ${TARGET_USER}"
echo " Home dir    : ${USER_HOME}"
echo " BirdNET dir : ${BIRDNET_DIR}"
echo "============================================================"

# If run via curl | bash without a local clone, clone the repo first
if [[ ! -f "${SRC_DIR}/frontend/index.html" ]]; then
  TMP_CLONE="$(mktemp -d /tmp/frognetpi.XXXXXX)"
  echo "[1/7] Cloning FrogNet-Pi repository from ${REPO_URL}..."
  git clone --depth 1 "${REPO_URL}" "${TMP_CLONE}"
  SRC_DIR="${TMP_CLONE}"
fi

# Step 1: Ensure BirdNET-Pi (AvianVisitors base) is installed on a fresh Raspberry Pi
if [[ ! -d "${BIRDNET_DIR}" ]]; then
  echo "[1/7] BirdNET-Pi not found at ${BIRDNET_DIR}. Cloning Twarner491/AvianVisitors base..."
  sudo dpkg --configure -a || true
  sudo apt-get update && sudo apt-get -y install git jq
  git clone -b avian-visitors --depth=1 https://github.com/Twarner491/AvianVisitors.git "${BIRDNET_DIR}"
  "${BIRDNET_DIR}/scripts/install_birdnet.sh"
else
  echo "[1/7] Existing BirdNET-Pi installation detected at ${BIRDNET_DIR}."
fi

# Step 2: Deploy FrogNet-Pi modern UI & API into ~/BirdNET-Pi/avian
echo "[2/7] Deploying FrogNet-Pi Lily Pad UI, API endpoints, and 82 frog/toad illustrations..."
mkdir -p "${AVIAN_DIR}/api" "${AVIAN_DIR}/frontend" "${AVIAN_DIR}/assets/illustrations" "${EXTRACTED_DIR}"

cp -f "${SRC_DIR}/api/"*.php "${AVIAN_DIR}/api/"
cp -rf "${SRC_DIR}/frontend/"* "${AVIAN_DIR}/frontend/"
cp -f "${SRC_DIR}/assets/favicon.png" "${AVIAN_DIR}/assets/favicon.png"
cp -f "${SRC_DIR}/assets/illustrations/"*.png "${AVIAN_DIR}/assets/illustrations/"

# Step 3: Deploy Frog-based logos & Classic Console header into ~/BirdNET-Pi/homepage
echo "[3/7] Installing FrogNet-Pi logos and Classic Console header..."
mkdir -p "${BIRDNET_DIR}/homepage/images"
cp -f "${SRC_DIR}/homepage/images/bnp.png" "${BIRDNET_DIR}/homepage/images/bnp.png"
cp -f "${SRC_DIR}/homepage/images/bird.png" "${BIRDNET_DIR}/homepage/images/bird.png"
cp -f "${SRC_DIR}/homepage/images/bird.svg" "${BIRDNET_DIR}/homepage/images/bird.svg"
cp -f "${SRC_DIR}/homepage/images/favicon.ico" "${BIRDNET_DIR}/homepage/images/favicon.ico"
if [[ -f "${SRC_DIR}/homepage/index.php" ]]; then
  cp -f "${SRC_DIR}/homepage/index.php" "${BIRDNET_DIR}/homepage/index.php"
fi

# Step 4: Lock BirdNET V2.4 strictly to the 41 Frog & Toad species (include + whitelist)
echo "[4/7] Configuring 41-species Anuran Include & Whitelist filters..."
cp -f "${SRC_DIR}/configs/include_species_list.txt" "${BIRDNET_DIR}/include_species_list.txt"
cp -f "${SRC_DIR}/configs/whitelist_species_list.txt" "${BIRDNET_DIR}/whitelist_species_list.txt"
ln -sf "${BIRDNET_DIR}/include_species_list.txt" "${BIRDNET_DIR}/scripts/include_species_list.txt"
ln -sf "${BIRDNET_DIR}/whitelist_species_list.txt" "${BIRDNET_DIR}/scripts/whitelist_species_list.txt"

# Ensure birdnet.conf sets SITE_NAME=FrogNET-Pi, Apprise defaults, and chorus tuning
if [[ -f "${BIRDNET_DIR}/birdnet.conf" ]]; then
  sed -i 's/^SITE_NAME=.*/SITE_NAME="FrogNET-Pi"/' "${BIRDNET_DIR}/birdnet.conf" || true
  sed -i 's/^APPRISE_NOTIFICATION_TITLE=.*/APPRISE_NOTIFICATION_TITLE="New FrogNET-Pi Detection"/' "${BIRDNET_DIR}/birdnet.conf" || true
  sed -i 's/^APPRISE_NOTIFY_NEW_SPECIES=.*/APPRISE_NOTIFY_NEW_SPECIES=0/' "${BIRDNET_DIR}/birdnet.conf" || true
  sed -i 's/^APPRISE_NOTIFY_NEW_SPECIES_EACH_DAY=.*/APPRISE_NOTIFY_NEW_SPECIES_EACH_DAY=1/' "${BIRDNET_DIR}/birdnet.conf" || true
  sed -i 's/^APPRISE_WEEKLY_REPORT=.*/APPRISE_WEEKLY_REPORT=1/' "${BIRDNET_DIR}/birdnet.conf" || true
  sed -i 's/^APPRISE_MINIMUM_SECONDS_BETWEEN_NOTIFICATIONS_PER_SPECIES=.*/APPRISE_MINIMUM_SECONDS_BETWEEN_NOTIFICATIONS_PER_SPECIES=30/' "${BIRDNET_DIR}/birdnet.conf" || true
  if [[ -n "${FROGNET_LATITUDE:-}" ]]; then
    sed -i "s/^LATITUDE=.*/LATITUDE=${FROGNET_LATITUDE}/" "${BIRDNET_DIR}/birdnet.conf" || true
  fi
  if [[ -n "${FROGNET_LONGITUDE:-}" ]]; then
    sed -i "s/^LONGITUDE=.*/LONGITUDE=${FROGNET_LONGITUDE}/" "${BIRDNET_DIR}/birdnet.conf" || true
  fi
  sed -i 's/^CONFIDENCE=.*/CONFIDENCE=0.15/' "${BIRDNET_DIR}/birdnet.conf" || true
  sed -i 's/^SENSITIVITY=.*/SENSITIVITY=1.0/' "${BIRDNET_DIR}/birdnet.conf" || true
  sed -i 's/^SF_THRESH=.*/SF_THRESH=0.03/' "${BIRDNET_DIR}/birdnet.conf" || true
  sed -i 's/^PRIVACY_THRESHOLD=.*/PRIVACY_THRESHOLD=0/' "${BIRDNET_DIR}/birdnet.conf" || true
  chmod 664 "${BIRDNET_DIR}/birdnet.conf" || true
fi

# Patch scripts/utils/analysis.py so filter_humans() does not truncate out the 41 anuran classes
# and run_analysis() ranks strictly within include_species_list.txt
if [[ -f "${BIRDNET_DIR}/scripts/utils/analysis.py" ]]; then
  python3 - "${BIRDNET_DIR}/scripts/utils/analysis.py" << 'PYEOF'
import sys
path = sys.argv[1]
with open(path, 'r') as f:
    text = f.read()

old_priv = """def filter_humans(predictions):
    conf = get_settings()
    priv_thresh = conf.getfloat('PRIVACY_THRESHOLD')
    human_cutoff = max(10, int(6000 * priv_thresh / 100.0))"""

new_priv = """def filter_humans(predictions):
    conf = get_settings()
    priv_thresh = conf.getfloat('PRIVACY_THRESHOLD')
    if priv_thresh <= 0:
        return predictions
    human_cutoff = max(10, int(6000 * priv_thresh / 100.0))"""

if 'if priv_thresh <= 0:' not in text:
    text = text.replace(old_priv, new_priv)

text = text.replace('prediction = prediction[:10]', 'prediction = prediction')

old_loop = """    confident_detections = []
    for time_slot, entries in raw_detections.items():
        sci_name, confidence = entries[0]
        log.info('%s-(%s_%s, %s)', time_slot, sci_name, names.get(sci_name, sci_name), confidence)"""

new_loop = """    confident_detections = []
    slots = list(raw_detections.items())
    human_flags = [
        max((s for n, s in ents if 'Human' in n), default=0.0) >= 0.03
        for _, ents in slots
    ]
    for idx, (time_slot, entries) in enumerate(slots):
        has_human = (
            human_flags[idx]
            or (idx > 0 and human_flags[idx - 1])
            or (idx < len(slots) - 1 and human_flags[idx + 1])
        )
        dog_engine_noise = max((s for n, s in entries if any(k in n for k in ('Dog', 'Engine'))), default=0.0)
        top_non_frog = max((s for n, s in entries if n not in include_list), default=0.0) if len(include_list) != 0 else 0.0
        if len(include_list) != 0:
            entries = [e for e in entries if e[0] in include_list] or [('Non-Anuran', 0.0)]
        if has_human:
            entries = [('Human_Noise', 0.0)]
        elif dog_engine_noise >= 0.06 or dog_engine_noise > entries[0][1]:
            entries = [('Ambient_Noise', 0.0)]
        elif top_non_frog >= 0.25 and top_non_frog > entries[0][1] * 2.5:
            entries = [('Bird_Bleed', 0.0)]
        sci_name, confidence = entries[0]
        log.info('%s-(%s_%s, %s)', time_slot, sci_name, names.get(sci_name, sci_name), confidence)"""

if 'human_flags' not in text:
    text = text.replace(old_loop, new_loop)

text = text.replace('for sci_name, confidence in entries:', 'for sci_name, confidence in entries[:1]:')

with open(path, 'w') as f:
    f.write(text)
PYEOF
fi

# Symlink ~/FrogNET-Pi -> ~/BirdNET-Pi and update ~/.bashrc so SSH prompt shows ~/FrogNET-Pi
ln -sfn "${BIRDNET_DIR}" "${USER_HOME}/FrogNET-Pi"
if [[ -f "${USER_HOME}/.bashrc" ]]; then
  sed -i 's|cd ~/BirdNET-Pi|cd ~/FrogNET-Pi|g' "${USER_HOME}/.bashrc" || true
fi

# Migrate database to frogs.db and rebrand classic BirdNET-Pi scripts & PHP views
echo "[4b/7] Migrating SQLite database to frogs.db and rebranding classic screens..."
if [[ -f "${BIRDNET_DIR}/scripts/birds.db" && ! -L "${BIRDNET_DIR}/scripts/birds.db" ]]; then
  mv -f "${BIRDNET_DIR}/scripts/birds.db" "${BIRDNET_DIR}/scripts/frogs.db"
fi
if [[ -f "${BIRDNET_DIR}/scripts/frogs.db" ]]; then
  ln -sf "${BIRDNET_DIR}/scripts/frogs.db" "${BIRDNET_DIR}/scripts/birds.db"
fi
find "${BIRDNET_DIR}/scripts" "${BIRDNET_DIR}/homepage" "${BIRDNET_DIR}/avian/api" -maxdepth 2 -type f \( -name "*.py" -o -name "*.php" -o -name "*.sh" \) -exec sed -i \
  -e 's/birds\.db/frogs.db/g' \
  -e 's/\$site_name = "BirdNET-Pi";/\$site_name = "FrogNET-Pi";/g' \
  -e 's/<title>BirdNET-Pi DB<\/title>/<title>FrogNET-Pi DB<\/title>/g' \
  -e 's/Best Bird Recordings/Best Frog \& Toad Recordings/g' {} + 2>/dev/null || true

# Step 5: Wire web root symlinks in ~/BirdSongs/Extracted
echo "[5/7] Wiring web root symlinks in ${EXTRACTED_DIR}..."
ln -sfn "${AVIAN_DIR}" "${EXTRACTED_DIR}/avian"
for f in index.html apt.js styles.css stamps.js stamps.css stamp-batch-root.js stamp-batch-root.css stamp-batch-a.js stamp-batch-a.css stamp-batch-b.js stamp-batch-b.css stamp-batch-c.js stamp-batch-c.css dims.json masks.json nest.webp lilypad.webp nest-eggs.webp favicon.ico favicon.png; do
  if [[ -f "${AVIAN_DIR}/frontend/${f}" ]]; then
    ln -sf "${AVIAN_DIR}/frontend/${f}" "${EXTRACTED_DIR}/${f}"
  fi
done

# Step 6: Install udev rule for Fyvadio HY-MIC07 USB Condenser Microphone & Mic Health Check
echo "[6/7] Installing udev audio rule and USB microphone health check timer..."
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y uhubctl 2>/dev/null || true
if [[ -f "${SRC_DIR}/scripts/frognet-mic-healthcheck.sh" ]]; then
  sudo cp -f "${SRC_DIR}/scripts/frognet-mic-healthcheck.sh" /usr/local/bin/frognet-mic-healthcheck.sh
  sudo chmod +x /usr/local/bin/frognet-mic-healthcheck.sh
  cat << 'EOF' | sudo tee /etc/systemd/system/frognet-mic-healthcheck.service >/dev/null
[Unit]
Description=FrogNET-Pi USB Microphone Health Check & Home Assistant Alert
After=network-online.target sound.target

[Service]
Type=oneshot
ExecStart=/usr/local/bin/frognet-mic-healthcheck.sh
EOF
  cat << 'EOF' | sudo tee /etc/systemd/system/frognet-mic-healthcheck.timer >/dev/null
[Unit]
Description=Run FrogNET-Pi USB Microphone Health Check every 5 minutes

[Timer]
OnBootSec=90s
OnUnitActiveSec=5min
Persistent=true

[Install]
WantedBy=timers.target
EOF
  sudo systemctl daemon-reload || true
  sudo systemctl enable --now frognet-mic-healthcheck.timer || true
fi
if [[ -f "${SRC_DIR}/configs/99-frog-mic.rules" ]]; then
  sudo cp -f "${SRC_DIR}/configs/99-frog-mic.rules" /etc/udev/rules.d/99-frog-mic.rules
  sudo udevadm control --reload-rules || true
  sudo udevadm trigger --subsystem-match=sound || true
fi

# Step 6b: Install rclone and configure optional nightly S3 backup timer (frognet-s3-sync.timer)
echo "[6b/7] Configuring nightly S3 backup service (frognet-s3-sync.timer)..."
if ! command -v rclone >/dev/null 2>&1; then
  sudo DEBIAN_FRONTEND=noninteractive apt-get update && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y rclone || true
fi
if [[ -f "${SRC_DIR}/scripts/frognet-s3-sync.sh" ]]; then
  cp -f "${SRC_DIR}/scripts/frognet-s3-sync.sh" "${USER_HOME}/frognet-s3-sync.sh"
  chmod +x "${USER_HOME}/frognet-s3-sync.sh"
  ln -sf "${USER_HOME}/frognet-s3-sync.sh" "${USER_HOME}/birdnet-s3-sync.sh"
  cat << EOF | sudo tee /etc/systemd/system/frognet-s3-sync.service >/dev/null
[Unit]
Description=FrogNET-Pi S3 Backup & Archival
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
User=${TARGET_USER}
ExecStart=${USER_HOME}/frognet-s3-sync.sh
Nice=15
IOSchedulingClass=idle
MemoryMax=256M
StandardOutput=journal
StandardError=journal
EOF
  cat << 'EOF' | sudo tee /etc/systemd/system/frognet-s3-sync.timer >/dev/null
[Unit]
Description=Run FrogNET-Pi S3 Backup & Archival Nightly

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
EOF
  sudo systemctl daemon-reload || true
  sudo systemctl enable --now frognet-s3-sync.timer || true
fi

# Step 7: Fix ownership, home directory traversal permissions, and restart services
echo "[7/7] Setting permissions and restarting BirdNET-Pi & web services..."
if [[ -f /usr/local/sbin/avian-caddy-refresh ]]; then
  sudo sed -i 's/birdnet \$hashword/frognet \$hashword/' /usr/local/sbin/avian-caddy-refresh || true
fi
if [[ -f "${BIRDNET_DIR}/scripts/security_refresh.sh" ]]; then
  sed -i 's/birdnet \$hashword/frognet \$hashword/' "${BIRDNET_DIR}/scripts/security_refresh.sh" || true
fi
sudo chmod 755 "${USER_HOME}" || true
chmod 644 "${BIRDNET_DIR}/birdnet.conf" 2>/dev/null || true
ln -sfn "${BIRDNET_DIR}" "${USER_HOME}/FrogNET-Pi"
sed -i 's|cd ~/BirdNET-Pi|cd ~/FrogNET-Pi|g' "${USER_HOME}/.bashrc" 2>/dev/null || true
sudo chown -R "${TARGET_USER}:${TARGET_USER}" "${AVIAN_DIR}" "${BIRDNET_DIR}/homepage" "${BIRDNET_DIR}/include_species_list.txt" "${BIRDNET_DIR}/whitelist_species_list.txt"
sudo systemctl enable --now icecast2.service livestream.service 2>/dev/null || true
sudo systemctl restart php*-fpm caddy icecast2.service livestream.service birdnet_recording.service birdnet_analysis.service birdnet_stats.service birdnet_log.service 2>/dev/null || true

echo ""
echo "============================================================"
echo " 🐸 FrogNet-Pi installation complete!"
echo " - Lily Pad Collage & Amphibian Atlas : http://$(hostname -I | awk '{print $1}')/"
echo " - Classic BirdNET-Pi Frog Console    : http://$(hostname -I | awk '{print $1}')/index.php"
echo "============================================================"
