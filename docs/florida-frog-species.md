# Supported Frog & Toad Species (`BirdNET_GLOBAL_6K_V2.4_Model_FP16`)

FrogNet-Pi locks detection and display strictly to the **41 frog & toad (anuran) species** natively trained in Cornell's `BirdNET_GLOBAL_6K_V2.4_Model_FP16` acoustic classifier.

Both [`configs/include_species_list.txt`](../configs/include_species_list.txt) and [`configs/whitelist_species_list.txt`](../configs/whitelist_species_list.txt) are populated with these 41 species so that:
1. Non-anuran vocalizations (birds, insects, mammals, human speech) are never saved.
2. BirdNET-Pi's eBird metadata checklist filter (`MData_Model`) never suppresses amphibian predictions.

Each species includes two custom kachō-e watercolor cutout illustrations in [`assets/illustrations/`](../assets/illustrations/) (`<slug>.png` resting/calling and `<slug>-2.png` leaping) with precomputed 1-bit collision masks in [`frontend/dims.json`](../frontend/dims.json) and [`frontend/masks.json`](../frontend/masks.json).

---

## Treefrogs (`Hylidae` — Genera `Dryophytes` & `Hyliola`)

| Scientific Name | Common Name | Florida Native / Present | Illustration Slug |
| :--- | :--- | :---: | :--- |
| *Dryophytes andersonii* | Pine Barrens Treefrog | ✅ (Panhandle) | `dryophytes-andersonii` |
| *Dryophytes arenicolor* | Canyon Treefrog | — | `dryophytes-arenicolor` |
| *Dryophytes avivoca* | Bird-voiced Treefrog | ✅ (Panhandle / North FL) | `dryophytes-avivoca` |
| *Dryophytes chrysoscelis* | Cope's Gray Treefrog | ✅ | `dryophytes-chrysoscelis` |
| *Dryophytes cinereus* | Green Treefrog | ✅ (Abundant statewide) | `dryophytes-cinereus` |
| *Dryophytes eximius* | Mountain Treefrog | — | `dryophytes-eximius` |
| *Dryophytes femoralis* | Pine Woods Treefrog | ✅ (Abundant statewide) | `dryophytes-femoralis` |
| *Dryophytes gratiosus* | Barking Treefrog | ✅ (Abundant statewide) | `dryophytes-gratiosus` |
| *Dryophytes squirellus* | Squirrel Treefrog | ✅ (Abundant statewide) | `dryophytes-squirellus` |
| *Dryophytes versicolor* | Gray Treefrog | — | `dryophytes-versicolor` |
| *Dryophytes wrightorum* | Arizona Treefrog | — | `dryophytes-wrightorum` |
| *Hyliola cadaverina* | California Treefrog | — | `hyliola-cadaverina` |
| *Hyliola regilla* | Pacific Chorus Frog | — | `hyliola-regilla` |

## Chorus & Cricket Frogs (`Hylidae` — Genera `Pseudacris` & `Acris`)

| Scientific Name | Common Name | Florida Native / Present | Illustration Slug |
| :--- | :--- | :---: | :--- |
| *Acris blanchardi* | Blanchard's Cricket Frog | — | `acris-blanchardi` |
| *Acris crepitans* | Northern Cricket Frog | ✅ (Panhandle) | `acris-crepitans` |
| *Acris gryllus* | Southern Cricket Frog | ✅ (Abundant statewide) | `acris-gryllus` |
| *Pseudacris brachyphona* | Mountain Chorus Frog | — | `pseudacris-brachyphona` |
| *Pseudacris brimleyi* | Brimley's Chorus Frog | — | `pseudacris-brimleyi` |
| *Pseudacris clarkii* | Spotted Chorus Frog | — | `pseudacris-clarkii` |
| *Pseudacris crucifer* | Spring Peeper | ✅ (North & Central FL) | `pseudacris-crucifer` |
| *Pseudacris feriarum* | Upland Chorus Frog | ✅ (Panhandle / North FL) | `pseudacris-feriarum` |
| *Pseudacris fouquettei* | Cajun Chorus Frog | — | `pseudacris-fouquettei` |
| *Pseudacris maculata* | Boreal Chorus Frog | — | `pseudacris-maculata` |
| *Pseudacris nigrita* | Southern Chorus Frog | ✅ (Abundant statewide) | `pseudacris-nigrita` |
| *Pseudacris ocularis* | Little Grass Frog | ✅ (Abundant statewide) | `pseudacris-ocularis` |
| *Pseudacris ornata* | Ornate Chorus Frog | ✅ (North & Central FL) | `pseudacris-ornata` |
| *Pseudacris streckeri* | Strecker's Chorus Frog | — | `pseudacris-streckeri` |
| *Pseudacris triseriata* | Western Chorus Frog | — | `pseudacris-triseriata` |

## True Frogs (`Ranidae` — Genus `Lithobates`)

| Scientific Name | Common Name | Florida Native / Present | Illustration Slug |
| :--- | :--- | :---: | :--- |
| *Lithobates capito* | Gopher Frog | ✅ (Sandhill / Scrub Ponds) | `Lithobates-capito` |
| *Lithobates catesbeianus* | American Bullfrog | ✅ (Statewide) | `lithobates-catesbeianus` |
| *Lithobates clamitans* | Green Frog | ✅ (North & Central FL) | `lithobates-clamitans` |
| *Lithobates grylio* | Pig Frog | ✅ (Abundant statewide) | `lithobates-grylio` |
| *Lithobates okaloosae* | Florida Bog Frog | ✅ (FL Endemic) | `lithobates-okaloosae` |
| *Lithobates palustris* | Pickerel Frog | ✅ (North FL) | `lithobates-palustris` |
| *Lithobates pipiens* | Northern Leopard Frog | — | `lithobates-pipiens` |
| *Lithobates septentrionalis* | Mink Frog | — | `lithobates-septentrionalis` |
| *Lithobates sphenocephalus* | Southern Leopard Frog | ✅ (Abundant statewide) | `lithobates-sphenocephalus` |
| *Lithobates sylvaticus* | Wood Frog | — | `lithobates-sylvaticus` |
| *Lithobates virgatipes* | Carpenter Frog | ✅ (North FL) | `lithobates-virgatipes` |

## True Toads (`Bufonidae` — Genera `Anaxyrus` & `Incilius`)

| Scientific Name | Common Name | Florida Native / Present | Illustration Slug |
| :--- | :--- | :---: | :--- |
| *Anaxyrus americanus* | American Toad | — | `anaxyrus-americanus` |
| *Anaxyrus cognatus* | Great Plains Toad | — | `anaxyrus-cognatus` |
| *Anaxyrus debilis* | Green Toad | — | `anaxyrus-debilis` |
| *Anaxyrus fowleri* | Fowler's Toad | ✅ (Panhandle) | `anaxyrus-fowlerii` |
| *Anaxyrus hemiophrys* | Canadian Toad | — | `anaxyrus-hemiophrys` |
| *Anaxyrus microscaphus* | Arizona Toad | — | `anaxyrus-microscaphus` |
| *Anaxyrus punctatus* | Red-spotted Toad | — | `anaxyrus-punctatus` |
| *Anaxyrus quercicus* | Oak Toad | ✅ (Abundant statewide) | `anaxyrus-quercicus` |
| *Anaxyrus speciosus* | Texas Toad | — | `anaxyrus-speciosus` |
| *Anaxyrus terrestris* | Southern Toad | ✅ (Abundant statewide) | `anaxyrus-terrestris` |
| *Anaxyrus woodhousii* | Woodhouse's Toad | — | `anaxyrus-woodhousii` |
| *Incilius nebulifer* | Gulf Coast Toad | ✅ (Introduced pockets) | `incilius-nebulifer` |

## Rain Frogs, Narrow-Mouthed Toads & Spadefoots (`Eleutherodactylidae`, `Microhylidae`, `Scaphiopodidae`)

| Scientific Name | Common Name | Florida Native / Present | Illustration Slug |
| :--- | :--- | :---: | :--- |
| *Eleutherodactylus cystignathoides* | Rio Grande Chirping Frog | — | `eleutherodactylus-cystignathoides` |
| *Eleutherodactylus planirostris* | Greenhouse Frog | ✅ (Abundant statewide) | `eleutherodactylus-planirostris` |
| *Gastrophryne carolinensis* | Eastern Narrow-mouthed Toad | ✅ (Abundant statewide) | `gastrophryne-carolinensis` |
| *Gastrophryne olivacea* | Great Plains Narrow-mouthed Toad | — | `gastrophryne-olivacea` |
| *Scaphiopus couchii* | Couch's Spadefoot | — | `scaphiopus-couchii` |
| *Scaphiopus holbrookii* | Eastern Spadefoot | ✅ (Statewide) | `scaphiopus-holbrookii` |
| *Spea bombifrons* | Plains Spadefoot | — | `spea-bombifrons` |
