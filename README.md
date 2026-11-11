# 🐸 FrogNet-Pi

**Standalone Raspberry Pi Frog & Toad Acoustic Detection Station**

FrogNet-Pi turns a Raspberry Pi and an omnidirectional USB condenser microphone (**Fyvadio HY-MIC07**, $48\text{ kHz}$ PCM) into a dedicated 24/7 amphibian chorus monitor. Powered by Cornell's `BirdNET_GLOBAL_6K_V2.4_Model_FP16`, it locks acoustic classification and UI presentation strictly to **41 frog & toad (anuran) species**, presenting both:

1. **The Lily Pad Collage & Amphibian Atlas (`/`)** — A watercolor specimen collage where detected frogs and toads gather on your pond (sized by call frequency), backed by an **empty watercolor lily pad** when no amphibians are calling, interactive chorus statistics, a postage-stamp **Amphibian Atlas** grouped by taxonomic family (`Hylidae`, `Ranidae`, `Bufonidae`, `Eleutherodactylidae`, `Microhylidae`, `Scaphiopodidae`), and species postcards with resting/leaping pose toggles, spectrogram playback, and iNaturalist/Wikipedia links.
2. **The Classic BirdNET-Pi Frog Console (`/index.php`, `/views.php`, `/todays_detections.php`)** — All traditional BirdNET-Pi management, live spectrogram, daily charts, weekly reports, and database tools re-themed with custom **FrogNET-Pi** logos and a one-click **Lily Pad Collage** toggle button.

---

## Hardware Architecture

| Component | Specification | Notes |
| :--- | :--- | :--- |
| **Compute Node** | Raspberry Pi 4B / 5 (or 3B+ 64-bit) | Debian Bookworm 64-bit Lite (` Raspberry Pi OS Lite (64-bit)`) |
| **Microphone** | **Fyvadio HY-MIC07** Conference USB Omnidirectional Condenser Mic | Amazon ASIN [`B0CP7ZSJK9`](https://www.amazon.com/dp/B0CP7ZSJK9) · $360^\circ$ pickup · $48\text{ kHz}$ 16-bit PCM USB Audio Class (plug-and-play `snd-usb-audio`) |
| **Acoustic Classifier** | `BirdNET_GLOBAL_6K_V2.4_Model_FP16` | Locked to 41 Anuran species via dual `include_species_list.txt` + `whitelist_species_list.txt` + SQL `ANURAN_FILTER` |
| **Archival Storage** | Local SD Card + Optional S3-Compatible Storage (`s3-remote:frognet-archive`) | Nightly online SQLite `.backup` + MP3 sync via [`scripts/frognet-s3-sync.sh`](scripts/frognet-s3-sync.sh) |

---

## Quick Start & Installation

### 1. Flash Raspberry Pi OS (64-bit Lite)
Use **Raspberry Pi Imager** to flash **Raspberry Pi OS Lite (64-bit, Bookworm)** onto a 32 GB+ microSD card:
- **Hostname**: `frognetpi`
- **Username**: `frognet`
- **SSH**: Enabled

### 2. Plug in the Fyvadio HY-MIC07 USB Microphone
Connect the **Fyvadio HY-MIC07** USB microphone before booting (and ensure its physical top touch-mute button shows **green / unmuted**).

### 3. Run the One-Line Installer
SSH into the Raspberry Pi (`ssh frognet@frognetpi.local`) and run:

```bash
curl -sSL https://raw.githubusercontent.com/bradlymcconnell/frognetpi/main/install.sh | bash
```

Or clone and install locally:

```bash
git clone https://github.com/bradlymcconnell/frognetpi.git
cd frognetpi
chmod +x install.sh
./install.sh
```

What `install.sh` does automatically:
1. Bootstraps [`Twarner491/AvianVisitors`](https://github.com/Twarner491/AvianVisitors) (a BirdNET-Pi fork) if `~/BirdNET-Pi` is not yet installed.
2. Deploys the FrogNet-Pi Lily Pad UI (`frontend/*`), API (`api/birdnet-api.php`, `api/cutout.php`, `api/menu.php`), and **82 watercolor frog & toad cutout illustrations** (`assets/illustrations/*.png`) with precomputed 1-bit collision masks (`frontend/dims.json` & `frontend/masks.json`).
3. Replaces all BirdNET-Pi bird logos (`homepage/images/bnp.png`, `bird.png`, `bird.svg`, `favicon.ico`) with custom FrogNet-Pi frog-on-lilypad artwork and installs `homepage/index.php` with a quick-jump **Lily Pad Collage** button.
4. Installs [`configs/include_species_list.txt`](configs/include_species_list.txt) and [`configs/whitelist_species_list.txt`](configs/whitelist_species_list.txt) so BirdNET V2.4 records **only** the 41 frog & toad species and never suppresses them via eBird avian checklist filtering.
5. Installs [`configs/99-frog-mic.rules`](configs/99-frog-mic.rules) to keep the Fyvadio HY-MIC07 USB microphone unmuted at 90% capture gain across reboots.

---

## Web Interfaces & URL Directory

| Interface | URL Path | Description |
| :--- | :--- | :--- |
| **Lily Pad Collage (Main UI)** | `http://frognetpi.local/` | Live frog & toad watercolor collage (or empty lily pad when quiet), time-window selector (`1H`, `12H`, `24H`, `7D`, `ALL`), Stats, and Amphibian Atlas |
| **Menu Drawer** | Top-right `menu` button on `/` | Live microphone audio stream + real-time FFT spectrogram, native `settings`, `system`, `logs`, `tools`, plus direct links to `classic console`, `today's calls`, `spectrogram`, and `overview` |
| **Species Postcard** | Click any frog or stamp (`/#sci=Dryophytes%20cinereus`) | High-res cutout with **resting** / **leaping** pose toggle, Wikipedia + **iNaturalist** links, taxonomy metadata, and playable recording spectrograms |
| **Classic BirdNET-Pi Console** | `http://frognetpi.local/index.php` | Full classic BirdNET-Pi frame with FrogNET-Pi banner, **Lily Pad Collage** button, Live Audio, and tabbed navigation |
| **Today's Calls (Classic)** | `http://frognetpi.local/todays_detections.php` | Real-time table of frog & toad calls with inline audio players |
| **Overview (Classic)** | `http://frognetpi.local/overview.php` | Daily tally, most active amphibian species, and solar activity bar |
| **Spectrogram (Classic)** | `http://frognetpi.local/spectrogram.php` | Full-window frequency spectrogram viewer |

---

## How the 3-Layer Anuran Filter Works

1. **Inclusion Filter (`include_species_list.txt`)**: Instructs BirdNET-Pi to discard all bird, mammal, insect, and human vocalizations and only save detections matching the 41 anuran species in `BirdNET_GLOBAL_6K_V2.4_Model_FP16`.
2. **eBird Metadata Whitelist (`whitelist_species_list.txt`)**: Prevents `BirdNET_GLOBAL_6K_V2.4_MData_Model_FP16` (which uses eBird checklist occurrence data) from zeroing out frog and toad probabilities.
3. **API SQL Guard (`ANURAN_FILTER` in `api/birdnet-api.php`)**: Every JSON endpoint (`stats`, `recent`, `lifelist`, `timeseries`, `firstseen`, `calendar`, `rhythm`, `hourly`, and `hours=dusk-to-dawn`) enforces an SQL `WHERE` clause restricting results strictly to the 11 anuran genera (`Acris`, `Anaxyrus`, `Dryophytes`, `Eleutherodactylus`, `Gastrophryne`, `Hyliola`, `Incilius`, `Lithobates`, `Pseudacris`, `Scaphiopus`, `Spea`).

See:
- [`docs/florida-frog-species.md`](docs/florida-frog-species.md) for the complete 41-species reference table.
- [`docs/detection-and-classification-training.md`](docs/detection-and-classification-training.md) for the full acoustic detection architecture, eBird meta-model bypass, and custom transfer-learning classifier (`train.py`) workflow.

---

## Local Demo & Artwork Rebuild Scripts

To preview the entire FrogNet-Pi UI locally (without a Raspberry Pi):

```bash
python3 scripts/demo_server.py
# Open http://127.0.0.1:8765/ (Lily Pad Collage, Menu, Stats, Scientific Species Atlas)
# Open http://127.0.0.1:8765/index.php (Classic FrogNET-Pi Console)
```

To extract the scientific naturalist frog/toad cutouts (`assets/illustrations/*.png`) and rebuild the 1-bit collision masks (`frontend/dims.json` & `frontend/masks.json`):

```bash
python3 scripts/extract_scientific_frogs.py
python3 scripts/build_masks.py
```

---

## Credits, Attribution & License

FrogNet-Pi is a derivative adaptation built directly on the shoulders of the open-source bioacoustics community:

- **[BirdNET & BirdNET-Lite](https://birdnet.cornell.edu/)** — K. Lisa Yang Center for Conservation Bioacoustics, Cornell Lab of Ornithology (Cornell University) and Chemnitz University of Technology.
- **[BirdNET-Pi](https://github.com/mcguirepr89/BirdNET-Pi)** — Originally created by **Patrick McGuire**, with ongoing community maintenance by **[Nachtzuster/BirdNET-Pi](https://github.com/Nachtzuster/BirdNET-Pi)**.
- **[AvianVisitors](https://github.com/Twarner491/AvianVisitors)** — Created by **Twarner491**, providing the modern collage web interface, PHP API (`api/*.php`), and frontend architecture (`frontend/*`) that FrogNet-Pi adapts for amphibian monitoring.

### License
In accordance with the upstream BirdNET-Lite, BirdNET-Pi, and AvianVisitors projects, FrogNet-Pi is released under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0)**. See [`LICENSE`](LICENSE) for the full text.
