# FrogNet-Pi: Acoustic Detection & Classification Training Architecture

This document details how **FrogNet-Pi** performs real-time acoustic detection and species classification of frog and toad vocalizations, how the underlying neural network was trained, why standard BirdNET-Pi installations suppress amphibians by default (and how FrogNet-Pi solves it), and how to train a custom transfer-learning classifier head (`Custom_Florida_Frogs.tflite`) for additional Florida species such as the invasive Cuban Treefrog (*Osteopilus septentrionalis*) and Cane Toad (*Rhinella marina*).

---

## 1. Base Pre-Trained Acoustic Classifier (`BirdNET_GLOBAL_6K_V2.4_Model_FP16`)

Out of the box, FrogNet-Pi uses the **BirdNET-Analyzer v2.4 Global 6K (`FP16`)** convolutional neural network developed by the **K. Lisa Yang Center for Conservation Bioacoustics at the Cornell Lab of Ornithology** in collaboration with **Chemnitz University of Technology** (Stefan Kahl et al.).

### 1.1 Training Corpus & Multi-Taxa Expansion
While earlier versions of BirdNET focused exclusively on birds, the **v2.4 (`GLOBAL_6K`)** training pipeline expanded its supervised training corpus to **6,522 acoustic classes**, explicitly incorporating **41 North American and Neotropical frog and toad species (Order Anura)** across 11 genera (`Acris`, `Anaxyrus`, `Dryophytes`, `Eleutherodactylus`, `Gastrophryne`, `Hyliola`, `Incilius`, `Lithobates`, `Pseudacris`, `Scaphiopus`, and `Spea`).

The anuran classes were trained on tens of thousands of labeled, research-grade 3-second vocalization windows sourced from:
1. **Macaulay Library (Cornell Lab of Ornithology)** — curated amphibian advertisement, territorial, and release call archives.
2. **Xeno-canto (`grp:amphibians`)** — community-verified anuran field recordings across diverse wetland acoustic environments.
3. **iNaturalist Research-Grade Bioacoustic Observations** — geotagged smartphone and field-recorder frog vocalizations validated by herpetologists.

### 1.2 End-to-End Signal Processing & CNN Architecture
```
[Fyvadio HY-MIC07 USB Condenser Mic]
        │  48,000 Hz, 16-bit Mono PCM (15-second WAV chunks)
        ▼
[Sliding Window Slicer]
        │  3.0-second frames (OVERLAP = 0.0s → 5 windows per 15s file)
        ▼
[Short-Time Fourier Transform (STFT) & Mel-Filterbank]
        │  Bandpass: 0 Hz – 15,000 Hz | FFT Window: 512 | Hop: 384
        │  Output: 2D Log-Mel Spectrogram (64 mel bins × 384 time steps)
        ▼
[Wide ResNet / EfficientNet Backbone (FP16 TFLite)]
        │  2D Depthwise-Separable Convolutions + Squeeze-and-Excitation Blocks
        │  Penultimate Layer: 1,024-dimensional Acoustic Embedding Vector
        ▼
[Classification Head + Sigmoid Activation (SENSITIVITY = 1.25)]
        │  6,522 raw class logits → Filtered to 41 Anuran Classes
        ▼
[3-Layer Anuran Isolation Gate (CONFIDENCE ≥ 0.70)]
        │  SQLite Insertion (birds.db) + WAV Clip & Spectrogram Extraction
```

| Stage | Parameter / Specification | Purpose in Frog & Toad Detection |
| :--- | :--- | :--- |
| **Audio Capture** | `48,000 Hz` sample rate, `1` channel (Mono), `15s` WAV chunks | Captures the full fundamental and overtone range of anuran advertisement calls ($100\text{ Hz}$ deep bullfrog jugs up to $6,500\text{ Hz}$ cricket frog clicks and micro-frog peeps). |
| **Spectrogram Front-End** | $3.0\text{ s}$ chunk, $64\times 384$ Mel-Spectrogram ($0\text{–}15\text{ kHz}$) | Separates steady narrowband insect stridulations (katydids/crickets above $4.5\text{ kHz}$) from frequency-modulated and pulsed amphibian trills. |
| **Neural Network** | `BirdNET_GLOBAL_6K_V2.4_Model_FP16.tflite` | 16-bit floating-point quantized TFLite model (~$26\text{ MB}$), executing in $\sim 180\text{ ms}$ per 3-second chunk on Raspberry Pi 4B / 5 ARM Cortex-A72/A76 cores. |

---

## 2. Why Default BirdNET-Pi Suppresses Frogs — And How FrogNet-Pi Solves It

A critical architectural pitfall occurs if you simply install standard BirdNET-Pi and expect it to detect frogs:

### 2.1 The eBird Meta-Model Problem (`BirdNET_GLOBAL_6K_V2.4_MData_Model_FP16.tflite`)
Standard BirdNET-Pi runs a secondary spatiotemporal meta-model (`MData_Model`) that takes `(Latitude, Longitude, Week_of_Year)` and outputs a prior occurrence probability for each of the 6,522 classes (`SF_THRESH=0.03`).
- **How `MData_Model` was trained**: It was trained exclusively on **eBird checklist frequency histograms**.
- **Why that breaks amphibian detection**: Because eBird only tracks birds, `MData_Model` has near-zero checklist observations for *Dryophytes cinereus*, *Lithobates catesbeianus*, or *Anaxyrus terrestris* at a given pond coordinate (e.g., `28.0000, -82.0000`). Consequently, `LocationFilter` strips the frog and toad species out of the active `species_list.txt` unless explicitly overridden.

### 2.2 FrogNet-Pi's 3-Layer Anuran Isolation Architecture
FrogNet-Pi turns the pretrained v2.4 classifier into a dedicated, 100% amphibian-only bioacoustic station without losing detection recall:

1. **Layer 1 — `configs/include_species_list.txt` (41 Anuran Species)**
   Restricts the classifier's candidate space strictly to the 41 frog and toad species in `BirdNET_GLOBAL_6K_V2.4`, discarding all 6,481 bird, mammal, insect, and environmental noise classes.
2. **Layer 2 — `configs/whitelist_species_list.txt` (41 Anuran Species)**
   Instructs BirdNET-Pi's `LocationFilter` to **bypass the eBird `MData_Model` spatiotemporal threshold (`SF_THRESH=0.03`)** for all 41 frog and toad species. Every anuran species remains permanently active year-round regardless of eBird checklist bias.
3. **Layer 3 — API SQL Enforcement (`ANURAN_FILTER` in `api/index.php`)**
   Every JSON endpoint (`/today`, `/recent`, `/species`, `/top`, `/summary`, `/hour-bins`) applies a strict SQL `WHERE Sci_Name IN (...)` filter so the Lily Pad Pond UI, Amphibian Atlas, and statistics views are guaranteed to display only frogs and toads.

---

## 3. Acoustic Inference Tuning for Nocturnal Frog Choruses

Frog and toad vocalizations differ fundamentally from daytime bird song: whereas daytime birds often sing in discrete territorial phrases, nocturnal amphibians frequently call in **dense, overlapping multi-species choruses** triggered by barometric pressure drops, high humidity, and warm rainfall.

FrogNet-Pi pre-configures [`configs/birdnet.conf.example`](../configs/birdnet.conf.example) with parameters tuned specifically for wetland chorus acoustics:

| Setting | FrogNet-Pi Value | Default BirdNET-Pi | Technical Rationale for Anuran Detection |
| :--- | :--- | :--- | :--- |
| **`CONFIDENCE`** | `0.70` | `0.70` | Requires a $\ge 70\%$ posterior probability before logging a detection to `birds.db`, preventing false positives from wind, rain patter, or passing vehicles. |
| **`SENSITIVITY`** | `1.25` | `1.00` | Adjusts the sigmoid temperature parameter ($\sigma(x / T)$). Raising sensitivity from `1.00` to `1.25` prevents a loud dominant chorus (e.g., dozens of Green Treefrogs) from suppressing the sigmoid score of a quieter co-occurring species (e.g., an Eastern Narrow-mouthed Toad or Greenhouse Frog calling in the same 3-second window). |
| **`OVERLAP`** | `0.0` | `0.0` | Slices each 15-second recording into five contiguous 3.0-second windows (`0–3s`, `3–6s`, `6–9s`, `9–12s`, `12–15s`), preventing sustained toad trills from generating redundant overlapping database entries. |
| **`RECORDING_LENGTH`** | `15` | `15` | Provides a full 15-second context audio clip in the web UI while still classifying at 3-second granularity. |

---

## 4. Training a Custom Classifier for Additional Florida Species (Transfer Learning)

While the base `BirdNET_GLOBAL_6K_V2.4` model covers **27 native and established Florida species** out of the box, two prominent invasive species in Central/South Florida are **not** included in the default 41 classes:
- **Cuban Treefrog (*Osteopilus septentrionalis*)** — raspy, snoring/grating advertisement call (`500 Hz – 2,800 Hz`).
- **Cane Toad / Marine Toad (*Rhinella marina*)** — low-frequency, motor-like drumming trill (`400 Hz – 900 Hz`).

### 4.1 How BirdNET v2.4 Transfer Learning (`train.py`) Works
You do **not** need to retrain the entire 6,522-class convolutional backbone from scratch. BirdNET-Analyzer v2.4 includes a built-in **feature-extraction transfer learning pipeline** (`birdnet_analyzer.train`):
1. Each 3-second `.wav` training recording is passed through the frozen `BirdNET_GLOBAL_6K_V2.4_Model_FP16` backbone up to the penultimate layer.
2. The model extracts a **1,024-dimensional acoustic embedding vector** that captures the harmonic spacing, pulse repetition rate, and spectral envelope of the call.
3. A lightweight custom classification head (1 or 2 dense layers with dropout and mixup augmentation) is trained on these 1,024-d embeddings and exported as a standalone `.tflite` classifier (`Custom_Florida_Frogs.tflite` + `Custom_Florida_Frogs_Labels.txt`).

### 4.2 Step-by-Step Custom Training Workflow

#### Step 1: Organize Labeled Training Audio by Species Folder
Create a training dataset directory where each subfolder is named `Sci_Name_Common Name` matching BirdNET's label convention, containing `15–50+` clean `.wav` or `.mp3` recordings per species (sourced from Xeno-canto, iNaturalist, Macaulay Library, or verified clips from `/home/frognet/BirdSongs/Extracted/`):

```text
custom_training_audio/
├── Dryophytes cinereus_Green Treefrog/
├── Dryophytes gratiosus_Barking Treefrog/
├── Dryophytes squirellus_Squirrel Treefrog/
├── Osteopilus septentrionalis_Cuban Treefrog/
├── Rhinella marina_Cane Toad/
├── Anaxyrus terrestris_Southern Toad/
├── Gastrophryne carolinensis_Eastern Narrow-mouthed Toad/
├── Eleutherodactylus planirostris_Greenhouse Frog/
├── Lithobates catesbeianus_American Bullfrog/
├── Lithobates sphenocephalus_Southern Leopard Frog/
└── Noise_Background Rain and Insects/
```

#### Step 2: Run the BirdNET-Analyzer Embedding Trainer
On a workstation (or directly on the Raspberry Pi 4/5 inside the `BirdNET-Pi` virtual environment under user `frognet`):

```bash
source /home/frognet/BirdNET-Pi/birdnet/bin/activate
cd /home/frognet/BirdNET-Pi/BirdNET-Analyzer

python3 -m birdnet_analyzer.train \
  --i /path/to/custom_training_audio \
  --o /home/frognet/BirdNET-Pi/custom_models/Custom_Florida_Frogs.tflite \
  --epochs 50 \
  --batch_size 32 \
  --learning_rate 0.001 \
  --hidden_units 128 \
  --dropout 0.25 \
  --mixup \
  --upsampling_mode repeat \
  --upsampling_ratio 0.5 \
  --fmin 0 \
  --fmax 15000
```

This generates two files:
- `/home/frognet/BirdNET-Pi/custom_models/Custom_Florida_Frogs.tflite`
- `/home/frognet/BirdNET-Pi/custom_models/Custom_Florida_Frogs_Labels.txt`

#### Step 3: Enable the Custom Classifier in `birdnet.conf` (Optional)
If you wish to switch FrogNet-Pi from the 41-species global backbone head to your custom Florida classifier head, set the custom classifier path in `/home/frognet/BirdNET-Pi/birdnet.conf` and restart analysis:

```ini
CUSTOM_CLASSIFIER=/home/frognet/BirdNET-Pi/custom_models/Custom_Florida_Frogs.tflite
```

```bash
sudo systemctl restart birdnet_analysis.service
```
