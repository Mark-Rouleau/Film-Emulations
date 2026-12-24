# Credits and sources

Measurement sources (used for color statistics only; no images are included in this repository):

- **Library of Congress**, Prints & Photographs Division: Farm Security Administration / Office of War Information color
  photographs (1939-45) and the John Margolies Roadside America photograph archive (1974-2008).
- **Indiana University Libraries**, Charles W. Cushman Photograph Collection.
- About 200 **Creative Commons**-licensed scans of 1960s-80s Kodachrome slides shared online by their owners.
- (2.0 work) About 2,000 openly licensed scans of Kodachrome slides on Flickr, found through Openverse (greens, skin from
  110 hand-checked faces, yellows), for the measured corrections of the 1974-2010 K25 / K64 profiles.
- Mark Rouleau's own raw photographs, rendered in Lightroom, as test images for comparing the profiles.
- A private collection of family slides (1939-55), photographed as camera copies.
- **Art Institute of Chicago** and **Minneapolis Institute of Art** collection images of dye-transfer and Cibachrome
  prints (analysis of the print presets only).

Published data:

- **Eastman Kodak Company**, publications E-55 (Kodachrome 25, 64 and 200 Professional) and E-88 (Kodachrome 64),
  June 2009. The curves in `data/` are our own traces of these PDFs.
- **Kodak** Q-60 K3 Kodachrome target reference data (1999:10 batch) - used for the gamut limit; not redistributed.
- **ANSI/ISO 5-3-1995** (ANSI/NAPM IT2.18-1996), Table 3: Status A spectral products. Used to fit the maps from
  Status A densities to dye amounts (`data/kodachrome25_statusA_map.csv`, `data/kodachrome64_statusA_map.csv`); only the
  fitted numbers are included, not the standard's table.
- **Ilford** Ilfochrome Classic datasheet (2003) - print preset check, and the contrast of the dye-bleach prints.
- **Ilford** Technical Information ILFOCHROME MICROGRAPHIC (undated) - curves, sensitivity and dyes of the dye-bleach print material
  (our traces are in `ektachrome/data/`; the publication is not included).
- **OwlMightyCh**, github.com/OwlMightyCh/film-scan-calibration: reflectances of Munsell chips, CC BY 4.0 - reds in the dye-bleach prints'
  exposure maps (used in a fit; the reflectances are not included).
- **Academy** rawtoaces-data (github.com/ampas/rawtoaces-data): camera sensor data for the second exposure map.
- **NIST** Reference Data Set of Human Skin Reflectance (Cooksey, Allen and Tsai, 2017, doi 10.6028/jres.122.026) - where the prints'
  red-detail step begins, above most skin (not included).
- **Adobe** DNG SDK default tone table - used during development to model Lightroom's rendering; not redistributed.

Methods and cross-checks:

- **Oklab** color space, Björn Ottosson.
- The 1974-2010 K25 / K64 profiles reuse this repository's Gold 200 model (`gold200/model.py`): the inverse of Lightroom's
  Adobe Standard tone and the camera-to-film fit.
- **Spektrafilm** (open-source film simulation): its Kodachrome 64 model was used as an independent cross-check of the
  exposure-dependent hue drift. None of its code or data is included in, or was used to build, these profiles.
- Ctein (ctein.com, The Online Photographer) on dye transfer printing; filmcolors.org; the Photrio forum.
